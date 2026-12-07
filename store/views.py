from django.db.models import Q
from django.shortcuts import render, get_object_or_404
from .models import Product
from category.models import Category
from cart.views import _cart_id
from cart.models import CartItem

from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from .utils import search_products, paginate_products

# Create your views here.
def home(request):
    products, keyword = search_products(request)
    products, custom_range = paginate_products(request, products, 4)
    context = {'products': products, 'keyword': keyword, 'custom_range': custom_range}
    return render(request, 'home.html', context)


def store(request, category_slug=None):
    products, keyword = search_products(request, category_slug)
    products, custom_range = paginate_products(request, products, 3)
    context = {'products': products, 'keyword': keyword, 'custom_range': custom_range}

    return render(request, 'store/store.html', context)


def product(request, category_slug, product_slug):
    selected_color = request.GET.get('color', 'Green')
    selected_size = request.GET.get('size', 'M')
    try:
        product = Product.objects.get(category__slug=category_slug, slug=product_slug)
        in_cart = CartItem.objects.filter(cart__key=_cart_id(request), product=product).exists()
    except Exception as e:
        raise e
    
    context = {
        'product': product, 
        'in_cart': in_cart,
        'selected_color': selected_color,
        'selected_size': selected_size,
        }
    return render(request, 'store/product.html', context)



def search(request, category_slug=None):
    products, keyword = search_products(request, category_slug)
    products, custom_range = paginate_products(request, products, 3)
    # products_count = products.count()
    path = ''
    path += "%s" % "&".join(["%s=%s" % (key, value) for (key, value) in request.GET.items() if not key=='page' and value])
    context = {
        'products': products,
        'keyword': keyword,
        # 'products_count': products_count,
        'custom_range': custom_range,
        'path': path
    }
    if 'store' in request.path:
        return render(request, 'store/store.html', context)
    else:
        return render(request, 'home.html', context)