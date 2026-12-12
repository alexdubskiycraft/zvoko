from django.urls import path
from order import views
from django.contrib.auth.views import LogoutView

urlpatterns = [
    path("total-products-in-cart/", views.total_products_in_cart, name="total_products_in_cart"),    
    path("add-to-cart/", views.add_to_cart, name = "add_to_cart"),
    path("cart/", views.BasketView.as_view(), name="cart"),
    path("cart/plus/<int:pk>/", views.plus_cart_item, name="plus_cart_item"),
    path("cart/minus/<int:pk>/", views.minus_cart_item, name="minus_cart_item"),
    path("cart/remove/<int:pk>/", views.remove_cart_item, name="remove_cart_item"),
    path("checkout/", views.OrderCreate.as_view(), name="checkout"),
    path("order/<slug:slug>/success/", views.OrderSuccess.as_view(), name="order_success"),
]