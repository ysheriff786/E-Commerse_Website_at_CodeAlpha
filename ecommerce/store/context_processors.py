from django.db.models import Sum

from .models import Cart, Product


def cart_summary(request):
    count = 0
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
        if cart:
            count = cart.items.aggregate(total=Sum('quantity'))['total'] or 0
    categories = (
        Product.objects.exclude(category='')
        .values_list('category', flat=True)
        .distinct()
        .order_by('category')
    )
    return {'cart_count': count, 'nav_categories': list(categories)}
