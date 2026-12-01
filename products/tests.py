from django.test import TestCase
from django.urls import reverse

from .models import Category, Order, OrderItem, Product, SizeVariant


class StorefrontTests(TestCase):
    def setUp(self):
        Product.objects.all().delete()
        self.category = Category.objects.create(category_name='Phones')
        self.product = Product.objects.create(
            product_name='Test Phone',
            category=self.category,
            price=500,
            product_desription='A test smartphone',
        )

    def test_product_listing_and_search(self):
        response = self.client.get(reverse('index'))
        self.assertContains(response, 'Test Phone')

        response = self.client.get(reverse('index'), {'q': 'phone'})
        self.assertContains(response, 'Test Phone')

        response = self.client.get(reverse('index'), {'q': 'missing'})
        self.assertNotContains(response, 'Test Phone')

    def test_every_listing_card_has_add_action_and_product_options(self):
        Product.objects.create(
            product_name='Second Phone',
            category=self.category,
            price=700,
            product_desription='Another test phone',
        )
        self.product.size_variant.add(SizeVariant.objects.create(size_name='Small'))

        response = self.client.get(reverse('index'))
        self.assertContains(response, '<strong>2</strong> items', html=True)
        self.assertEqual(response.content.decode().count('Add to bag'), 2)
        self.assertContains(response, 'name="select_size"')

    def test_cart_add_update_and_remove(self):
        add_url = reverse('add_to_cart', args=[self.product.slug])
        response = self.client.post(add_url, {'quantity': '2'})
        self.assertRedirects(response, reverse('get_product', args=[self.product.slug]))

        cart = self.client.session['cart']
        item_key = next(iter(cart))
        update_url = reverse('update_cart', args=[item_key])
        self.client.post(update_url, {'quantity': '3'})
        self.assertEqual(self.client.session['cart'][item_key], 3)

        remove_url = reverse('remove_from_cart', args=[item_key])
        self.client.post(remove_url)
        self.assertEqual(self.client.session['cart'], {})

    def test_demo_checkout_creates_order_and_clears_cart(self):
        self.client.post(
            reverse('add_to_cart', args=[self.product.slug]),
            {'quantity': '2'},
        )
        checkout_response = self.client.get(reverse('checkout'))
        self.assertContains(checkout_response, 'No card details are requested')
        self.assertContains(checkout_response, 'Place demo order')

        response = self.client.post(reverse('place_order'), {
            'customer_name': 'Test Shopper',
            'email': 'shopper@example.com',
            'shipping_address': '1 Test Street',
            'payment_method': Order.PaymentMethod.DEMO,
        })
        order = Order.objects.get()
        self.assertRedirects(
            response,
            reverse('order_confirmation', kwargs={'order_uid': order.uid}),
        )
        item = OrderItem.objects.get(order=order)
        self.assertEqual(order.total, 1000)
        self.assertEqual(order.payment_status, Order.PaymentStatus.DEMO_PAID)
        self.assertEqual(item.quantity, 2)
        self.assertEqual(self.client.session['cart'], {})

    def test_buy_now_adds_product_and_opens_checkout(self):
        response = self.client.post(
            reverse('add_to_cart', args=[self.product.slug]),
            {'quantity': '1', 'next': 'checkout'},
        )

        self.assertRedirects(
            response,
            reverse('checkout'),
            fetch_redirect_response=False,
        )
        checkout_response = self.client.get(reverse('checkout'))
        self.assertContains(checkout_response, 'Test Phone')

    def test_invalid_checkout_keeps_cart_and_does_not_create_order(self):
        self.client.post(
            reverse('add_to_cart', args=[self.product.slug]),
            {'quantity': '1'},
        )
        response = self.client.post(reverse('place_order'), {
            'customer_name': 'Test Shopper',
            'email': 'invalid-email',
            'shipping_address': '1 Test Street',
            'payment_method': Order.PaymentMethod.DEMO,
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Enter a valid email address')
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(sum(self.client.session['cart'].values()), 1)

    def test_checkout_with_empty_cart_returns_to_cart(self):
        response = self.client.get(reverse('checkout'))
        self.assertRedirects(response, reverse('cart_detail'))

    def test_duplicate_product_names_get_unique_slugs(self):
        second = Product.objects.create(
            product_name='Test Phone',
            category=self.category,
            price=600,
            product_desription='Another test phone',
        )
        self.assertNotEqual(self.product.slug, second.slug)
