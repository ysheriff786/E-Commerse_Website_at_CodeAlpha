from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from store.models import Cart, CartItem, Product
from .models import Order

User = get_user_model()

ADDRESS = {
    'recipient': 'Jane Doe',
    'phone': '555-0100',
    'address_line': '12 Main St',
    'city': 'Springfield',
    'postal_code': '12345',
    'country': 'USA',
}


def create_product(name='Test Widget'):
    return Product.objects.create(
        name=name,
        description='A widget for tests',
        price=Decimal('9.99'),
        stock_quantity=10,
    )


class CheckoutAddressTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            'demo', 'demo@example.com', 'DemoPass123!'
        )
        self.product = create_product()
        cart, _ = Cart.objects.get_or_create(user=self.user)
        CartItem.objects.create(cart=cart, product=self.product, quantity=1)
        self.client.login(username='demo', password='DemoPass123!')

    def test_checkout_page_shows_address_fields(self):
        response = self.client.get('/orders/checkout/')
        self.assertEqual(response.status_code, 200)
        for field in ADDRESS:
            self.assertContains(response, 'name="%s"' % field)

    def test_checkout_without_address_creates_no_order(self):
        self.client.post('/orders/checkout/', {})
        self.assertEqual(Order.objects.filter(user=self.user).count(), 0)

    def test_checkout_with_missing_city_creates_no_order(self):
        data = dict(ADDRESS)
        data['city'] = ''
        self.client.post('/orders/checkout/', data)
        self.assertEqual(Order.objects.filter(user=self.user).count(), 0)

    def test_checkout_with_address_creates_order_with_address(self):
        self.client.post('/orders/checkout/', ADDRESS)
        order = Order.objects.get(user=self.user)
        self.assertEqual(order.recipient, 'Jane Doe')
        self.assertEqual(order.phone, '555-0100')
        self.assertEqual(order.address_line, '12 Main St')
        self.assertEqual(order.city, 'Springfield')
        self.assertEqual(order.postal_code, '12345')
        self.assertEqual(order.country, 'USA')

    def test_order_history_shows_delivery_address(self):
        self.client.post('/orders/checkout/', ADDRESS)
        response = self.client.get('/orders/')
        self.assertContains(response, '12 Main St')
