from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth import views, logout as auth_logout
from django.http import HttpResponseRedirect
from django.urls import path
from apps.cart.views import add_to_cart, cart, checkout
from apps.core.views import frontpage, shop, signup, login_system
from apps.product.views import product


def logout_view(request):
    auth_logout(request)
    return HttpResponseRedirect('/')


urlpatterns = [
    path('', frontpage, name='frontpage'),
    path('signup/', signup, name='signup'),
    path('logout/', logout_view, name='logout'),
    path('login/', views.LoginView.as_view(template_name='core/login.html'), name='login'),
    path('shop/', shop, name='shop'),
    path('shop/<slug:slug>/', product, name='product'),
    path('cart/', cart, name='cart'),
    path('cart/checkout/', checkout, name='checkout'),
    path('add_to_cart/<int:product_id>/', add_to_cart, name='add_to_cart'),
    path("admin/", admin.site.urls),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
