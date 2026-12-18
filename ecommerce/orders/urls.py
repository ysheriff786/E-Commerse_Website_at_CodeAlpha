from django.urls import path

from . import views

urlpatterns = [
    path('', views.order_history, name='order_history'),
    path('checkout/', views.checkout, name='checkout'),
    path('<int:order_id>/reject/', views.reject_order, name='reject_order'),
]
