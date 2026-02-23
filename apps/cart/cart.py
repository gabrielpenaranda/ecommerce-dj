from django.conf import settings
from apps.product.models import Product


class Cart(object):

    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(settings.CART_SESSION_ID)

        if not cart:
            cart = self.session[settings.CART_SESSION_ID] = {}
        
        self.cart = cart


    def __iter__(self):
        for p in self.cart.keys():
            self.cart[str(p)]['product'] = Product.objects.get(pk=p)
            yield self.cart[str(p)]


    def __len__(self):
        return sum(item['quantity'] for item in self.cart.values())
    

    def save(self):
        self.session[settings.CART_SESSION_ID] = self.cart
        self.session.modified = True


    def add(self, product_id, quantity=1, update_quantity=False):
        product_id = str(product_id)

        if product_id not in self.cart:
            """ self.cart[product_id]['quantity'] = {'quantity': 1, 'id': product_id} """
            self.cart[product_id] = {'quantity': 1, 'id': product_id}
        
        if update_quantity:
            self.cart[product_id]['quantity'] += int(quantity)

            if self.cart[product_id]['quantity'] == 0:
                self.remove(product_id)
        else:
            self.cart[product_id]['quantity'] = quantity
        
        self.save()


    def remove(self, product_id):
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()


    def get_quantity(self, product_id):
        """Obtiene la cantidad de un producto en el carrito"""
        product_id_str = str(product_id)
        return self.cart.get(product_id_str, {}).get('quantity', 0)

    def contains(self, product_id) :
        """Verifica si un producto está en el carrito"""
        return str(product_id) in self.cart

    def get_items_count(self):
        """Obtiene el número total de items (no cantidad)"""
        return len(self.cart)