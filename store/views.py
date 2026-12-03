from django.shortcuts import render, get_object_or_404
from .models import Product
from category.models import Category
from cart.views import _cart_id
from cart.models import CartItem

# Create your views here.
def home(request):
    products = Product.objects.all().filter(is_available=True)
    context = {'products': products}
    return render(request, 'home.html', context)


def store(request, category_slug=None):
    category = None
    products = None

    if category_slug:
        # category = Category.objects.get(slug=category_slug)
        category = get_object_or_404(Category, slug=category_slug)
        products = Product.objects.filter(category=category, is_available=True)
    else:    
        products = Product.objects.all().filter(is_available=True)
    context = {'products': products}
    return render(request, 'store/store.html', context)


def product(request, category_slug, product_slug):
    try:
        product = Product.objects.get(category__slug=category_slug, slug=product_slug)
        in_cart = CartItem.objects.filter(cart__key=_cart_id(request), product=product).exists()
    except Exception as e:
        raise e
    
    context = {'product': product, 'in_cart': in_cart}
    return render(request, 'store/product.html', context)
