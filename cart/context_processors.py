from .models import Cart, CartItem
from .views import _cart_id

def counter(request):
    if 'admin' in request.path:
        return {}
    else:
        count = 0
        try:
            cart = Cart.objects.get(key=_cart_id(request))
            cart_items = CartItem.objects.filter(cart=cart)
            
            for item in cart_items:
                count += item.quantity
        except:
            pass

        return dict(count=count)
            