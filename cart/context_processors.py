from .models import Cart, CartItem
from .views import _cart_id

def counter(request):
    if 'admin' in request.path:
        return {}
    else:
        count = 0
        try:
            cart = Cart.objects.filter(key=_cart_id(request))
            if request.user.is_authenticated:
                cart_items = CartItem.objects.filter(user=request.user)
            else:
                cart_items = CartItem.objects.filter(cart=cart[:1])
            
            for item in cart_items:
                count += item.quantity
        except:
            pass

        return dict(count=count)
            