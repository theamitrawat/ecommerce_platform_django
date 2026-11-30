from django.shortcuts import render
from django.db.models import Q

from products.models import Product


def index(request):
    query = request.GET.get('q', '').strip()
    products = Product.objects.prefetch_related(
        'product_images',
        'size_variant',
        'color_variant',
    ).select_related('category')
    if query:
        products = products.filter(
            Q(product_name__icontains=query)
            | Q(product_desription__icontains=query)
            | Q(category__category_name__icontains=query)
        )
    context = {'products': products, 'search_query': query}
    return render(request, 'home/index.html', context)
