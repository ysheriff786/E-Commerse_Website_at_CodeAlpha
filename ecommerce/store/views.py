import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Cart, CartItem, Product


SORT_OPTIONS = {
    'featured': ('-is_featured', 'id'),
    'price_asc': ('price', 'id'),
    'price_desc': ('-price', 'id'),
    'newest': ('-created_at', 'id'),
}


def _cart_for(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


def home(request):
    all_products = Product.objects.all()
    products = all_products
    query = request.GET.get('q', '').strip()
    selected_category = request.GET.get('category', '').strip()
    sort = request.GET.get('sort', 'featured')
    if sort not in SORT_OPTIONS:
        sort = 'featured'

    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )
    if selected_category:
        products = products.filter(category=selected_category)

    products = products.order_by(*SORT_OPTIONS[sort])
    categories = list(
        all_products.exclude(category='')
        .values_list('category', flat=True)
        .distinct()
        .order_by('category')
    )
    featured = (
        all_products.filter(is_featured=True).first()
        or all_products.first()
    )
    stats = all_products.aggregate(avg_rating=Avg('rating'))
    return render(request, 'home.html', {
        'products': products,
        'categories': categories,
        'query': query,
        'selected_category': selected_category,
        'sort': sort,
        'product_count': products.count(),
        'product_total': all_products.count(),
        'category_count': len(categories),
        'avg_rating': stats['avg_rating'],
        'featured': featured,
    })


def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    related_products = (
        Product.objects.filter(category=product.category)
        .exclude(id=product.id)
        .order_by('-is_featured', 'id')[:3]
    )
    return render(request, 'product_detail.html', {
        'product': product,
        'related_products': related_products,
    })


@login_required
def cart_view(request):
    cart = _cart_for(request.user)
    items = list(cart.items.select_related('product').order_by('id'))
    total = sum((item.line_total for item in items), 0)
    return render(request, 'cart.html', {'cart_items': items, 'total': total})


@require_POST
def cart_add(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {'ok': False, 'message': 'Please log in to add items to your cart.'},
            status=401,
        )

    try:
        if request.content_type == 'application/json':
            payload = json.loads(request.body or '{}')
        else:
            payload = request.POST
        product_id = int(payload.get('product_id'))
        quantity = int(payload.get('quantity', 1))
    except (TypeError, ValueError, json.JSONDecodeError):
        return JsonResponse(
            {'ok': False, 'message': 'Invalid product or quantity.'},
            status=400,
        )

    if quantity < 1:
        return JsonResponse(
            {'ok': False, 'message': 'Quantity must be at least 1.'},
            status=400,
        )

    product = get_object_or_404(Product, id=product_id)
    cart = _cart_for(request.user)
    existing = CartItem.objects.filter(cart=cart, product=product).first()
    new_quantity = (existing.quantity if existing else 0) + quantity

    if new_quantity > product.stock_quantity:
        return JsonResponse(
            {'ok': False, 'message': f'Only {product.stock_quantity} in stock.'},
            status=400,
        )

    if existing:
        existing.quantity = new_quantity
        existing.save(update_fields=['quantity'])
    else:
        CartItem.objects.create(cart=cart, product=product, quantity=quantity)

    count = sum(i.quantity for i in cart.items.all())
    return JsonResponse({
        'ok': True,
        'message': f'Added {product.name} to cart.',
        'cart_count': count,
    })


@login_required
@require_POST
def cart_update(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    try:
        quantity = int(request.POST.get('quantity', 1))
    except (TypeError, ValueError):
        messages.error(request, 'Invalid quantity.')
        return redirect('cart')

    if quantity < 1:
        messages.error(request, 'Quantity must be at least 1.')
        return redirect('cart')

    if quantity > item.product.stock_quantity:
        messages.error(
            request,
            f'Only {item.product.stock_quantity} in stock for {item.product.name}.',
        )
        return redirect('cart')

    item.quantity = quantity
    item.save(update_fields=['quantity'])
    messages.success(request, 'Cart updated.')
    return redirect('cart')


@login_required
@require_POST
def cart_remove(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    item.delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('cart')
