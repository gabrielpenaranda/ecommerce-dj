from django.shortcuts import render
from django.http import HttpResponse
from .cart import Cart


def add_to_cart(request, product_id: int) -> HttpResponse:
    cart = Cart(request)
    
    cart.add(product_id=product_id, quantity=1)  # ✅ CORRECTO

    return render(request, 'cart/menu_cart.html')


def cart(request):
    return render(request, 'cart/cart.html')


def checkout(request):
    return render(request, 'cart/checkout.html')