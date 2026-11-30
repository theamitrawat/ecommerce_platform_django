from django.contrib import messages
from django.db import transaction
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from products.forms import CheckoutForm
from products.models import Order, OrderItem, Product


def get_product(request, slug):
    product = get_object_or_404(
        Product.objects.prefetch_related('product_images', 'size_variant', 'color_variant'),
        slug=slug,
    )
    return render(request, 'product/product.html', context={'product': product})


def _cart(request):
    cart = request.session.get('cart', {})
    return cart if isinstance(cart, dict) else {}


@require_POST
def add_to_cart(request, slug):
    product = get_object_or_404(Product, slug=slug)
    try:
        quantity = int(request.POST.get('quantity', '1'))
    except (TypeError, ValueError):
        return HttpResponseBadRequest('Quantity must be a whole number.')
    if quantity < 1 or quantity > 99:
        return HttpResponseBadRequest('Choose a quantity from 1 to 99.')

    cart = _cart(request)
    size_uid = request.POST.get('select_size', '')
    color_uid = request.POST.get('select_color', '')
    size = product.size_variant.filter(uid=size_uid).first() if size_uid else None
    color = product.color_variant.filter(uid=color_uid).first() if color_uid else None
    if (size_uid and size is None) or (color_uid and color is None):
        return HttpResponseBadRequest('The selected option is unavailable for this product.')
    key = f'{product.uid}:{size.uid if size else ""}:{color.uid if color else ""}'
    cart[key] = min(int(cart.get(key, 0)) + quantity, 99)
    request.session['cart'] = cart
    messages.success(request, f'{product.product_name} added to your cart.')
    if request.POST.get('next') == 'checkout':
        return redirect('checkout')
    if request.POST.get('next') == 'cart':
        return redirect('cart_detail')
    return redirect('get_product', slug=slug)


def _cart_lines(request):
    cart = _cart(request)
    parsed = []
    product_ids = set()
    for item_key, raw_quantity in cart.items():
        parts = item_key.split(':')
        if len(parts) != 3:
            continue
        product_uid, size_uid, color_uid = parts
        try:
            quantity = max(1, min(int(raw_quantity), 99))
        except (TypeError, ValueError):
            continue
        parsed.append((item_key, product_uid, size_uid, color_uid, quantity))
        product_ids.add(product_uid)

    products = {str(product.uid): product for product in Product.objects.filter(uid__in=product_ids).prefetch_related('product_images', 'size_variant', 'color_variant')}
    lines = []
    valid_cart = {}
    total = 0
    for item_key, product_uid, size_uid, color_uid, quantity in parsed:
        product = products.get(product_uid)
        if product is None:
            continue
        size = next((option for option in product.size_variant.all() if str(option.uid) == size_uid), None) if size_uid else None
        color = next((option for option in product.color_variant.all() if str(option.uid) == color_uid), None) if color_uid else None
        if (size_uid and size is None) or (color_uid and color is None):
            continue
        unit_price = product.price + (size.price if size else 0) + (color.price if color else 0)
        subtotal = unit_price * quantity
        lines.append({'item_key': item_key, 'product': product, 'quantity': quantity, 'size': size, 'color': color, 'unit_price': unit_price, 'subtotal': subtotal})
        valid_cart[item_key] = quantity
        total += subtotal
    if valid_cart != cart:
        request.session['cart'] = valid_cart
    return lines, total


def cart_detail(request):
    lines, total = _cart_lines(request)
    return render(request, 'cart/cart.html', {'lines': lines, 'total': total})


@require_GET
def checkout(request):
    lines, total = _cart_lines(request)
    if not lines:
        messages.warning(request, 'Add something to your bag before checking out.')
        return redirect('cart_detail')

    user = request.user
    initial = {
        'customer_name': user.get_full_name() if user.is_authenticated else '',
        'email': user.email if user.is_authenticated else '',
    }
    form = CheckoutForm(initial=initial)
    return render(request, 'cart/checkout.html', {
        'form': form,
        'lines': lines,
        'total': total,
    })


@require_POST
def place_order(request):
    lines, total = _cart_lines(request)
    if not lines:
        messages.warning(request, 'Your bag is empty.')
        return redirect('cart_detail')

    form = CheckoutForm(request.POST)
    if not form.is_valid():
        return render(request, 'cart/checkout.html', {
            'form': form,
            'lines': lines,
            'total': total,
        })

    payment_method = form.cleaned_data['payment_method']
    payment_status = (
        Order.PaymentStatus.DEMO_PAID
        if payment_method == Order.PaymentMethod.DEMO
        else Order.PaymentStatus.PENDING
    )
    with transaction.atomic():
        order = Order.objects.create(
            customer_name=form.cleaned_data['customer_name'],
            email=form.cleaned_data['email'],
            shipping_address=form.cleaned_data['shipping_address'],
            payment_method=payment_method,
            payment_status=payment_status,
            total=total,
        )
        for line in lines:
            OrderItem.objects.create(
                order=order,
                product=line['product'],
                product_name=line['product'].product_name,
                unit_price=line['unit_price'],
                quantity=line['quantity'],
                size_name=line['size'].size_name if line['size'] else '',
                color_name=line['color'].color_name if line['color'] else '',
            )

    request.session['cart'] = {}
    if payment_method == Order.PaymentMethod.DEMO:
        messages.success(request, 'Demo payment completed. No real payment was taken.')
    else:
        messages.success(request, 'Your demo order was placed. Payment is due on delivery.')
    return redirect('order_confirmation', order_uid=order.uid)


@require_GET
def order_confirmation(request, order_uid):
    order = get_object_or_404(
        Order.objects.prefetch_related('items'),
        uid=order_uid,
    )
    return render(request, 'cart/order_confirmation.html', {'order': order})

@require_POST
def update_cart(request, item_key):
    cart = _cart(request)
    key = item_key
    if key not in cart:
        return redirect('cart_detail')
    try:
        quantity = int(request.POST.get('quantity', '1'))
    except (TypeError, ValueError):
        return HttpResponseBadRequest('Quantity must be a whole number.')
    if quantity <= 0:
        cart.pop(key, None)
    elif quantity <= 99:
        cart[key] = quantity
    else:
        return HttpResponseBadRequest('Choose a quantity from 1 to 99.')
    request.session['cart'] = cart
    return redirect('cart_detail')


@require_POST
def remove_from_cart(request, item_key):
    cart = _cart(request)
    cart.pop(item_key, None)
    request.session['cart'] = cart
    return redirect('cart_detail')
