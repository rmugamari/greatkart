from django.shortcuts import render, redirect
from store.models import Product
from .models import Cart, CartItem
# Create your views here.

def _cart_id(request):
    cart = request.session.session_key
    if not cart:
        cart = request.session.create()
    return cart

def add_cart_item(request, product_id):
    product = Product.objects.get(id=product_id)  #get the product
    try:
        cart = Cart.objects.get(key=_cart_id(request))  # get the cart using the cart id present in the session
    except Cart.DoesNotExist:
        cart = Cart.objects.create(
            key = _cart_id(request),
        )
    cart.save()

    try:
        cartitem = CartItem.objects.get(product=product, cart=cart)
        cartitem.quantity += 1
    except CartItem.DoesNotExist:
        cartitem = CartItem.objects.create(
            product = product,
            cart = cart,
            quantity = 1
        )
    cartitem.save()
    return redirect('cart')

def remove_cart_item(request, product_id):
    cart = Cart.objects.get(key=_cart_id(request))  # get the cart using the cart id present in the session
    product = Product.objects.get(id=product_id)  #get the product
    cartitem = CartItem.objects.get(product=product, cart=cart)
    cartitem.quantity -= 1
    cartitem.save()
    if cartitem.quantity <=0:
        cartitem.delete()

    return redirect('cart')    

def delete_cart_item(request, product_id):
    cart = Cart.objects.get(key=_cart_id(request))  # get the cart using the cart id present in the session
    product = Product.objects.get(id=product_id)  #get the product
    cartitem = CartItem.objects.get(product=product, cart=cart)
    cartitem.delete()
    return redirect('cart')

def cart(request):
    cart = None
    cartitems = None
    total = 0
    try:
        cart = Cart.objects.get(key=_cart_id(request))
        cartitems = CartItem.objects.filter(cart=cart, is_active=True)
    except:
        pass

    for item in cartitems:
        total += item.quantity * item.product.price

    tax = (2*total)/100
    grand_total = total + tax 

    context = {'cartitems': cartitems, 'total': total, 'tax': tax, 'grand_total':grand_total}
    return render(request, 'cart/cart.html', context)