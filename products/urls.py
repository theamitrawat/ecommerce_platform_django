from django.urls import path

from products.views import (
    add_to_cart,
    cart_detail,
    checkout,
    get_product,
    order_confirmation,
    place_order,
    remove_from_cart,
    update_cart,
)

urlpatterns = [
    path('cart/', cart_detail, name='cart_detail'),
    path('cart/add/<slug:slug>/', add_to_cart, name='add_to_cart'),
    path('cart/update/<str:item_key>/', update_cart, name='update_cart'),
    path('cart/remove/<str:item_key>/', remove_from_cart, name='remove_from_cart'),
    path('checkout/', checkout, name='checkout'),
    path('checkout/place-order/', place_order, name='place_order'),
    path('orders/<uuid:order_uid>/', order_confirmation, name='order_confirmation'),
    path('<slug:slug>/', get_product, name='get_product'),
]
