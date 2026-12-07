from operator import attrgetter

from django.shortcuts import render, redirect
from store.models import Product, Variation
from .models import Cart, CartItem

# Create your views here.

def _cart_id(request):
    cart = request.session.session_key
    if not cart:
        cart = request.session.create()
    return cart

def add_cart_item(request, product_id):
    product = Product.objects.get(id=product_id)  #get the product
    product_variation = []
    if request.method == 'POST':
        for item in request.POST:
            key = item   #color or size
            value = request.POST[key]  #blue or S

            try:
                variation = Variation.objects.get(product=product, category__iexact=key, value__iexact=value)
                product_variation.append(variation)
            except:
                pass

    try:
        cart = Cart.objects.get(key=_cart_id(request))  # get the cart using the cart id present in the session
    except Cart.DoesNotExist:
        cart = Cart.objects.create(
            key = _cart_id(request),
        )
        cart.save()

    is_product_variation_exists = False
    print('Product variations:', product_variation)
    is_cart_item_exists = CartItem.objects.filter(product=product, cart=cart).exists()
    if is_cart_item_exists:
        # existing variation -> database
        # current variation -> product variation
        # item id -> database
        cartitems = CartItem.objects.filter(product=product, cart=cart)
        ex_var_list = []
        id = []
        for item in cartitems:
            # ex_var_list.append(list(item.variations.all()))
            ex_var_list.append(
                sorted(list(item.variations.all()), key=attrgetter("category"))
            )
            id.append(item.id)

        product_variation.sort(key=attrgetter("category"))
        print('Existing Variations:', ex_var_list)
        if product_variation in ex_var_list:
            # increase the cart item quantity
            index = ex_var_list.index(product_variation)
            item_id = id[index]
            item = CartItem.objects.get(product=product, id=item_id)
            item.quantity += 1
            item.save()
            is_product_variation_exists = True
        else:
            is_product_variation_exists = False

    if not is_cart_item_exists or not is_product_variation_exists:
        cartitem = CartItem.objects.create(
            product = product,
            cart = cart,
            quantity = 1,

        )
        cartitem.variations.add(*product_variation)
        cartitem.save()
    return redirect('cart')

def remove_cart_item(request, product_id, item_id):
    cart = Cart.objects.get(key=_cart_id(request))  # get the cart using the cart id present in the session
    product = Product.objects.get(id=product_id)  #get the product
    try:
        cartitem = CartItem.objects.get(cart=cart, product=product, id=item_id)
        cartitem.quantity -= 1
        cartitem.save()
        if cartitem.quantity <=0:
            cartitem.delete()
    except:
        pass
    return redirect('cart')    

def delete_cart_item(request, product_id, item_id):
    cart = Cart.objects.get(key=_cart_id(request))  # get the cart using the cart id present in the session
    product = Product.objects.get(id=product_id)  #get the product
    cartitem = CartItem.objects.get(cart=cart, product=product, id=item_id)
    cartitem.delete()
    return redirect('cart')

def cart(request):
    cart = None
    cartitems = None
    total = 0
    grand_total = 0
    tax = 0
    try:
        cart = Cart.objects.get(key=_cart_id(request))
        cartitems = CartItem.objects.filter(cart=cart, is_active=True)
    except:
        pass

    if cartitems:
        for item in cartitems:
            total += item.quantity * item.product.price

        tax = (2*total)/100
        grand_total = total + tax 

    context = {'cartitems': cartitems, 'total': total, 'tax': tax, 'grand_total':grand_total}
    return render(request, 'cart/cart.html', context)