from decimal import Decimal

from django.core.management.base import BaseCommand

from store.models import Product


IMAGE_PARAMS = '?w=900&q=80&auto=format&fit=crop'

PRODUCTS = [
    {
        'name': 'Wireless Headphones',
        'category': 'Electronics',
        'price': Decimal('59.99'),
        'stock_quantity': 12,
        'image_url': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e' + IMAGE_PARAMS,
        'description': 'Immersive over-ear sound, plush memory-foam cushions, and 40-hour battery life for work, travel, and everything between.',
        'rating': Decimal('4.8'),
        'review_count': 214,
        'is_featured': True,
    },
    {
        'name': 'Smart Watch',
        'category': 'Electronics',
        'price': Decimal('89.50'),
        'stock_quantity': 8,
        'image_url': 'https://images.unsplash.com/photo-1523275335684-37898b6baf30' + IMAGE_PARAMS,
        'description': 'A crisp AMOLED display, seven-day battery, and gentle activity reminders in a slim, everyday silhouette.',
        'rating': Decimal('4.7'),
        'review_count': 168,
        'is_featured': False,
    },
    {
        'name': 'Laptop Backpack',
        'category': 'Accessories',
        'price': Decimal('39.00'),
        'stock_quantity': 15,
        'image_url': 'https://images.unsplash.com/photo-1553062407-98eeb64c6a62' + IMAGE_PARAMS,
        'description': 'Water-resistant everyday carry with a padded 16-inch laptop sleeve, hidden pockets, and a luggage pass-through.',
        'rating': Decimal('4.6'),
        'review_count': 132,
        'is_featured': False,
    },
    {
        'name': 'Ceramic Mug',
        'category': 'Home',
        'price': Decimal('12.99'),
        'stock_quantity': 25,
        'image_url': 'https://images.unsplash.com/photo-1514228742587-6b1558fcca3d' + IMAGE_PARAMS,
        'description': 'Hand-glazed stoneware with a comfortable handle and a balanced weight that makes every coffee feel like a ritual.',
        'rating': Decimal('4.9'),
        'review_count': 96,
        'is_featured': False,
    },
    {
        'name': 'Desk Lamp',
        'category': 'Home',
        'price': Decimal('27.75'),
        'stock_quantity': 10,
        'image_url': 'https://images.unsplash.com/photo-1507473885765-e6ed057f782c' + IMAGE_PARAMS,
        'description': 'Warm, flicker-free LED light with three brightness levels and a minimal profile designed for focused work.',
        'rating': Decimal('4.7'),
        'review_count': 74,
        'is_featured': False,
    },
    {
        'name': 'Notebook Set',
        'category': 'Stationery',
        'price': Decimal('14.25'),
        'stock_quantity': 30,
        'image_url': 'https://images.unsplash.com/photo-1517842645767-c639042777db' + IMAGE_PARAMS,
        'description': 'Three lay-flat notebooks with thick, fountain-pen-friendly paper for plans, sketches, and good ideas.',
        'rating': Decimal('4.8'),
        'review_count': 61,
        'is_featured': False,
    },
    {
        'name': 'Mechanical Keyboard',
        'category': 'Electronics',
        'price': Decimal('109.00'),
        'stock_quantity': 14,
        'image_url': 'https://images.unsplash.com/photo-1587829741301-dc798b83add3' + IMAGE_PARAMS,
        'description': 'Tactile hot-swappable switches, a compact 75% layout, and a solid aluminum frame built for long typing sessions.',
        'rating': Decimal('4.9'),
        'review_count': 187,
        'is_featured': True,
    },
    {
        'name': 'Portable Speaker',
        'category': 'Electronics',
        'price': Decimal('64.00'),
        'stock_quantity': 9,
        'image_url': 'https://images.unsplash.com/photo-1608043152269-423dbba4e7e1' + IMAGE_PARAMS,
        'description': 'Room-filling 360-degree sound, 12-hour playtime, and a splash-proof shell made for weekends away.',
        'rating': Decimal('4.6'),
        'review_count': 143,
        'is_featured': False,
    },
    {
        'name': 'Insulated Water Bottle',
        'category': 'Accessories',
        'price': Decimal('24.50'),
        'stock_quantity': 22,
        'image_url': 'https://images.unsplash.com/photo-1602143407151-7111542de6e8' + IMAGE_PARAMS,
        'description': 'Double-wall stainless steel keeps drinks cold for 24 hours or hot for 12, with a leak-proof sip lid.',
        'rating': Decimal('4.8'),
        'review_count': 205,
        'is_featured': False,
    },
    {
        'name': 'Polarized Sunglasses',
        'category': 'Accessories',
        'price': Decimal('45.00'),
        'stock_quantity': 11,
        'image_url': 'https://images.unsplash.com/photo-1511499767150-a48a237f0083' + IMAGE_PARAMS,
        'description': 'Lightweight acetate frames with glare-cutting polarized lenses and full UV400 protection for bright days.',
        'rating': Decimal('4.5'),
        'review_count': 58,
        'is_featured': False,
    },
]


class Command(BaseCommand):
    help = 'Creates or refreshes the demo catalog without overwriting existing stock levels.'

    def handle(self, *args, **options):
        created_count = 0
        for data in PRODUCTS:
            initial_stock = data['stock_quantity']
            defaults = {k: v for k, v in data.items() if k != 'stock_quantity'}
            product, created = Product.objects.update_or_create(
                name=data['name'],
                defaults=defaults,
            )
            if created:
                product.stock_quantity = initial_stock
                product.save(update_fields=['stock_quantity'])
                created_count += 1
            elif product.stock_quantity == 0 and product.review_count == 0:
                product.stock_quantity = initial_stock
                product.save(update_fields=['stock_quantity'])
        self.stdout.write(self.style.SUCCESS(
            f'Catalog ready: {Product.objects.count()} product(s), {created_count} newly created.'
        ))
