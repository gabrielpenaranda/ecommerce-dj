from django.contrib.auth import login
from django.shortcuts import render, redirect
from django.db.models import Q
from django.http import HttpResponse
from django.db.models import QuerySet

from .forms import SignUpForm

from apps.product.models import Product, Category


def frontpage(request) -> HttpResponse:
    products : QuerySet[Product] = Product.objects.all()[0:8]
    return render(request, 'core/frontpage.html', {'products': products})


def signup(request) -> HttpResponse:
    if request.method == "POST":
        form = SignUpForm(request.POST)

        if form.is_valid():
            user = form.save()

            login(request, user)

            return redirect('frontpage')
    else:
        form = SignUpForm()

    return render(request, 'core/signup.html', {'form': form})


def login_system(request) -> HttpResponse:
    return render(request, 'core/login.html')


def shop(request) -> HttpResponse:
    categories: QuerySet[Category] = Category.objects.all()
    products: QuerySet[Product] = Product.objects.all()

    active_category: str | None = request.GET.get('category', '')

    if active_category:
        products: QuerySet[Product] = Product.objects.filter(category__slug=active_category)

    query: str = request.GET.get('query', '')

    if query:
        products: QuerySet[Product] = Product.objects.filter(Q(name__icontains=query) | Q(description__icontains=query))

    context: dict[str, QuerySet | str] = {
        'categories': categories,
        'products': products,
        'active_category': active_category,
    }
    return render(request, 'core/shop.html', context)