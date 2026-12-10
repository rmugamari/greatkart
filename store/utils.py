from .models import Product, Category
from django.db.models import Q
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage

from django.utils.http import url_has_allowed_host_and_scheme


def safe_next_redirect(request, fallback="dashboard"):
    next_url = request.POST.get("next") or request.GET.get("next")
    is_safe = bool(next_url) and url_has_allowed_host_and_scheme(
        url=next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    )
    if is_safe:
        return next_url
    return fallback

def search_products(request, category_slug=None):
    keyword = ''
    if 'keyword' in request.GET:
        keyword = request.GET['keyword']

    if category_slug:
        category = Category.objects.get(slug=category_slug)
        products = Product.objects.filter(Q(category=category) & Q(is_available=True) & (Q(name__icontains=keyword) | Q(price__icontains=keyword)))
    else:    
        products = Product.objects.filter(Q(is_available=True) & (Q(name__icontains=keyword) | Q(price__icontains=keyword)))

    return products, keyword


def paginate_products(request, products, results=4):

    page = 1
    if 'page' in request.GET:
        page = request.GET.get('page')
        
    paginator = Paginator(products, results)

    try:
        products = paginator.page(page)
    except PageNotAnInteger:
        products = paginator.page(1)
    except EmptyPage:
        products = paginator.page(paginator.num_pages)

    leftindex = (int(page)-1)
    if leftindex < 1:
        leftindex = 1

    rightindex = (int(page)+2)
    if rightindex > paginator.num_pages:
        rightindex = paginator.num_pages + 1

    custom_range = range(leftindex, rightindex)

    return products, custom_range