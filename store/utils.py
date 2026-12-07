from .models import Product, Category
from django.db.models import Q
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage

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