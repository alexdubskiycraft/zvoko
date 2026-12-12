from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.views.generic import ListView, CreateView, DetailView
from .models import *
from .forms import OrderForm
from django.http import JsonResponse
from django.urls import reverse_lazy

@login_required
@require_POST
def add_to_cart(request):
    product_id = request.POST.get('product_id')
    quantity = int(request.POST.get('quantity', 1))
    product = Product.objects.get(id=product_id)

    basket_product, created = Basket.objects.get_or_create(
        user=request.user,
        product=product,
        defaults={'quantity': quantity}
    )  

    if not created:
        basket_product.quantity += quantity
        basket_product.save()

    return redirect(request.META.get('HTTP_REFERER', '/'))      

def total_products_in_cart(request):
    if not request.user.is_authenticated:
        return JsonResponse({'total': 0})

    basket_products = Basket.objects.filter(user=request.user)
    total = sum(item.quantity for item in basket_products)

    return JsonResponse({'total': total}) 

@login_required
@require_POST
def plus_cart_item(request, pk):
    item = get_object_or_404(Basket, id=pk, user=request.user)

    if item.quantity < item.product.quantity:
        item.quantity += 1
        item.save()

    return redirect('cart')

@login_required
@require_POST
def minus_cart_item(request, pk):
    item = get_object_or_404(Basket, id=pk, user=request.user)

    if item.quantity > 1:
        item.quantity -= 1
        item.save()
    else:
        item.delete()

    return redirect('cart')

@login_required
@require_POST
def remove_cart_item(request, pk):
    item = get_object_or_404(Basket, id=pk, user=request.user)
    item.delete()

    return redirect('cart')

class BasketView(LoginRequiredMixin, ListView):
    model = Basket
    template_name = "order/basket.html"
    context_object_name = "items"

    def get_queryset(self):
        items = Basket.objects.all()
        return items.filter(user=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        items = context["items"]
        context["total_price"] = round(sum(item.total_price for item in items), 2)
        context["total_quantity"] = sum(item.quantity for item in items)
        return context

class OrderCreate(LoginRequiredMixin, CreateView):
    model = Order
    form_class = OrderForm
    template_name = "order/checkout.html"

    def get(self, request, *args, **kwargs):
        if not Basket.objects.filter(user=request.user).exists():
            return redirect('cart')
        return super().get(request, *args, **kwargs)

    def get_initial(self):
        return {
            "firstname": self.request.user.first_name,
            "surname": self.request.user.last_name,
            "email": self.request.user.email,
        }

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        items = Basket.objects.filter(user=self.request.user)
        context["items"] = items
        context["total_price"] = round(sum(item.total_price for item in items), 2)
        context["total_quantity"] = sum(item.quantity for item in items)
        return context

    def form_valid(self, form):
        items = Basket.objects.filter(user=self.request.user)

        if not items:
            return redirect('cart')

        for item in items:
            if item.quantity > item.product.quantity:
                form.add_error(None, f"Товару «{item.product.name}» в наявності лише {item.product.quantity} шт.")
                return self.form_invalid(form)

        form.instance.user = self.request.user
        response = super().form_valid(form)

        for item in items:
            OrderProduct.objects.create(
                order=self.object,
                product=item.product,
                price=item.product.price,
                quantity=item.quantity
            )
            item.product.quantity -= item.quantity
            item.product.save()

        items.delete()

        return response

    def get_success_url(self):
        return reverse_lazy("order_success", kwargs={"slug": self.object.id})

class OrderSuccess(LoginRequiredMixin, DetailView):
    model = Order
    template_name = "order/order_success.html"
    context_object_name = "order"
    slug_field = "id"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        orders = Order.objects.all()
        return orders.filter(user=self.request.user)
