from django.shortcuts import redirect, render
from django.http import HttpResponse, JsonResponse
from cart.models import CartItem
from .forms import OrderForm
from .models import Order, Payment, OrderedProduct
from store.models import Product

import datetime
import json

#Email imports
from django.template.loader import render_to_string
from django.core.mail import EmailMessage
# from django.core.mail import send_mail
from django.conf import settings


# Create your views here.
def ordercomplete(request):
    order_number = request.GET.get('order_number')
    transID = request.GET.get('payment_id')

    try:
        order = Order.objects.get(order_number=order_number, is_ordered=True)
        ordered_products = OrderedProduct.objects.filter(order_id=order.id)

        subtotal = 0
        for i in ordered_products:
            subtotal += i.product_price * i.quantity

        payment = Payment.objects.get(payment_id=transID)

        context = {
            'order': order,
            'ordered_products': ordered_products,
            'order_number': order.order_number,
            'transID': payment.payment_id,
            'payment': payment,
            'subtotal': subtotal,
        }
        return render(request, 'order/ordercomplete.html', context)
    except(Payment.DoesNotExist, Order.DoesNotExist):
        return redirect('home')
    
def payment(request):
    body = json.loads(request.body)
    order = Order.objects.get(user=request.user, is_ordered=False, order_number=body['orderID'])

    # Store transaction details inside Payment model 
    payment = Payment(
        user = request.user,
        payment_id = body['transID'],
        payment_method = body['payment_method'],
        amount_paid = order.order_total,
        status = body['status'],
    )
    payment.save()

    order.payment = payment
    order.is_ordered = True
    order.save()

    # Move the cart items to Ordered Product table
    cartitems = CartItem.objects.filter(user=request.user)
    for item in cartitems:
        orderedproduct = OrderedProduct(
            order_id = order.id,
            payment = payment,
            user_id = request.user.id,
            product_id = item.product_id,
            quantity = item.quantity,
            product_price = item.product.price,
            ordered = True,
        )
        orderedproduct.save()

        orderedproduct.variations.set(item.variations.all())
        orderedproduct.save()

        # Reduce the quantity of the sold products
        product = Product.objects.get(id=item.product_id)
        product.stock -=item.quantity
        product.save()

    # Clear cart
    cartitems.delete()

    # Send order received eamil to customer
    mail_subject = 'Order Confirmation'
    message = render_to_string('order/order_received_email.html',{
        'user': request.user,
        'order': order,
    })
    to_email = request.user.email
    # email_from = settings.EMAIL_HOST_USER
    email_from = settings.MAILERS["default"]["OPTIONS"]["username"]
    send_email = EmailMessage(mail_subject, message, to=[to_email], from_email=email_from)
    send_email.send()

    # Send order number and transaction id back to sendData method via JsonResponse
    data = {
        'order_number': order.order_number,
        'transID': payment.payment_id,
    }
    return JsonResponse(data)



def placeorder(request):
    user = request.user

    cartitems = CartItem.objects.filter(user=user)
    if cartitems.count() <= 0:
        return redirect('store')

    total = 0
    tax = 0
    grand_total = 0
    for item in cartitems:
        total += (item.product.price * item.quantity)

    tax = (2*total)/100
    grand_total = total + tax

    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            # order = Order.objects.create(
            #     first_name = form.cleaned_data('first_name'),
            #     last_name = form.cleaned_data('last_name'),
            #     phone = form.cleaned_data('phone'),
            #     email = form.cleaned_data('email'),
            #     address_line_1 = form.cleaned_data('address_line_1'),
            #     address_line_2 = form.cleaned_data('address_line_2'),
            #     country = form.cleaned_data('contry'),
            #     state = form.cleaned_data('state'),
            #     city = form.cleaned_data('city'),
            #     pincode = form.cleaned_data('pincode'),
            #     order_note = form.cleaned_data('order_note'),
            # )
            order = form.save(commit=False)
            order.user = user
            order.order_total = grand_total
            order.tax = tax
            order.ip = request.META.get('REMOTE_ADDR')
            order.save()

            #Generate order number
            yr = int(datetime.date.today().strftime('%Y'))
            mt = int(datetime.date.today().strftime('%m'))
            dt = int(datetime.date.today().strftime('%d'))
            d = datetime.date(yr, mt, dt)
            current_date = d.strftime("%Y%m%d")  #20261225
            order.order_number = current_date + str(order.id)
            order.save()

            context = {
                'order': order,
                'cartitems': cartitems,
                'total': total,
                'tax': tax,
                'grand_total': grand_total,
            }
            return render(request, 'order/payment.html', context)

    return redirect('checkout')
