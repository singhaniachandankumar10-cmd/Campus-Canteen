
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path(
        'add-to-cart/<int:food_id>/',
        views.add_to_cart,
        name='add_to_cart'
    ),

    path('cart/', views.cart, name='cart'),

    path(
        'cart/update/<str:cart_key>/',
        views.update_cart,
        name='update_cart'
    ),

    path(
        'cart/remove/<str:cart_key>/',
        views.remove_from_cart,
        name='remove_from_cart'
    ),

    path('cart/clear/', views.clear_cart, name='clear_cart'),
]
