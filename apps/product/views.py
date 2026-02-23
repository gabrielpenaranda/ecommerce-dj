from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from django.db.models import QuerySet
from .models import Product


def product(request, slug: str) -> HttpResponse:
    product: QuerySet[Product] | None = get_object_or_404(Product, slug=slug)

    context: dict[str, QuerySet | str] = {
        'product': product,
    }

    return render(request, 'product/product.html', context)
