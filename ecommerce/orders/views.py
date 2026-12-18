import secrets
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from store.models import Cart
from .models import Order, OrderItem


def _cart_for(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


def generate_confirmation_code():
    while True:
        code = ''.join(secrets.choice('0123456789') for _ in range(6))
        if not Order.objects.filter(confirmation_code=code).exists():
            return code


@login_required
def checkout(request):
    cart = _cart_for(request.user)
    items = list(cart.items.select_related('product').order_by('id'))
    total = sum((item.product.price * item.quantity for item in items), Decimal('0.00'))

    if request.method == 'POST':
        missing = [
            field for field in (
                'recipient', 'phone', 'address_line', 'city', 'postal_code', 'country'
            )
            if not str(request.POST.get(field, '')).strip()
        ]
        if missing:
            messages.error(
                request,
                'Please provide your delivery details: ' + ', '.join(missing) + '.'
            )
            return redirect('checkout')
        try:
            with transaction.atomic():
                db_items = list(
                    Cart.objects.select_for_update()
                    .get(id=cart.id)
                    .items.select_related('product')
                )
                if not db_items:
                    raise ValueError('Your cart is empty.')

                total = Decimal('0.00')
                for item in db_items:
                    product = item.product
                    if item.quantity > product.stock_quantity:
                        raise ValueError(
                            f'Not enough stock for {product.name}. '
                            f'Only {product.stock_quantity} available.'
                        )
                    total += product.price * item.quantity

                order = Order.objects.create(
                    user=request.user,
                    total_amount=total,
                    status='confirmed',
                    confirmation_code=generate_confirmation_code(),
                    recipient=request.POST['recipient'],
                    phone=request.POST['phone'],
                    address_line=request.POST['address_line'],
                    city=request.POST['city'],
                    postal_code=request.POST['postal_code'],
                    country=request.POST['country'],
                )
                for item in db_items:
                    product = item.product
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        product_name=product.name,
                        unit_price=product.price,
                        quantity=item.quantity,
                    )
                    product.stock_quantity -= item.quantity
                    product.save(update_fields=['stock_quantity'])

                cart.items.all().delete()
        except ValueError as exc:
            messages.error(request, str(exc))
            return redirect('cart')

        messages.success(
            request,
            f'Order #{order.id} confirmed. You can review it any time in your order history.',
        )
        return redirect('order_history')

    return render(request, 'checkout.html', {'cart_items': items, 'total': total})


@login_required
def order_history(request):
    orders = list(
        request.user.orders.prefetch_related('items').order_by('-created_at')
    )
    total_spent = sum((order.total_amount for order in orders), Decimal('0.00'))
    return render(request, 'orders.html', {
        'orders': orders,
        'total_spent': total_spent,
        'latest_order': orders[0] if orders else None,
    })


@login_required
def reject_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if order.user_id != request.user.id:
        return redirect('order_history')
    if order.status != 'cancelled':
        order.status = 'cancelled'
        order.save(update_fields=['status'])
        messages.success(request, f'Order #{order.id} has been rejected.')
    return redirect('order_history')

