
from django.shortcuts import render, redirect
from .forms import RegistrationForm
from .models import Account
from django.contrib import auth, messages
from django.contrib.auth.decorators import login_required

# Verification email
from django.contrib.sites.shortcuts import get_current_site
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import EmailMessage

from cart.models import Cart, CartItem
from cart.views import _cart_id

from store.utils import safe_next_redirect

from operator import attrgetter

import requests

# Create your views here.

def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            first_name = form.cleaned_data['first_name']
            last_name = form.cleaned_data['last_name']
            phone_number = form.cleaned_data['phone_number']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            username = email.split('@')[0]

            user = Account.objects.create_user(
                first_name = first_name,
                last_name = last_name,
                username = username,
                email = email,
                password = password,
            )
            user.phone_number = phone_number
            user.save()

            # User Activation
            current_site = get_current_site(request)
            main_subject = 'Please activate you account'
            message = render_to_string('account/account_verification_email.html', {
                'user': user,
                'domain': current_site,
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token': default_token_generator.make_token(user),
            })
            to_email = email
            send_email = EmailMessage(main_subject, message, to=[to_email])
            send_email.send()

            # messages.success(request, 'Thank you for registering with us. We have send you a verification email to your email address. Pleaes verify it.')
            return redirect('/account/login/?command=verification&email='+email)
    else:
        form = RegistrationForm()

    context = {'form': form}
    return render(request, 'account/register.html', context)


def login(request):
    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']
        

        user = auth.authenticate(email=email, password=password)
        if user is not None:
            try:
                cart = Cart.objects.get(key=_cart_id(request))
                is_cart_exists = CartItem.objects.filter(cart=cart).exists()
                if is_cart_exists:
                    cartitems = CartItem.objects.filter(cart=cart)

                    # Getting product variations by cart id
                    product_variation = []
                    # product_variation2 = []
                    for item in cartitems:
                        # variation = item.variations.all()
                        # product_variation.append(list(variation))
                        # product_variation.append(
                        #     sorted(list(item.variations.all()), key=attrgetter("category"))
                        # )
                        product_variation.append(
                            {
                                'id': item.id,
                                'quantity': item.quantity,
                                'variation': sorted(list(item.variations.all()), key=attrgetter("category")),
                            }
                        )


                    # Get the cart items under the user's name
                    cartitems = CartItem.objects.filter(user=user)
                    ex_var_list = []
                    id = []
                    for item in cartitems:
                        # ex_var_list.append(list(item.variations.all()))
                        ex_var_list.append(
                            sorted(list(item.variations.all()), key=attrgetter("category"))
                        )
                        id.append(item.id)

                    for pv in product_variation:
                        if pv['variation'] in ex_var_list:
                            index = ex_var_list.index(pv['variation'])
                            item_id = id[index]
                            item = CartItem.objects.get(id=item_id)
                            item.quantity += pv['quantity']
                            item.user = user
                            item.save()
                        else:
                            # cartitems = CartItem.objects.filter(cart=cart)
                            # for item in cartitems:
                            #     item.user = user
                            #     item.save()
                            item = CartItem.objects.get(id=pv['id'])
                            item.user = user
                            item.save()
            except:
                pass

            auth.login(request, user)
            messages.success(request, 'You are now logged in!')
            # return redirect(request.GET['next'] if 'next' in request.GET else 'dashboard')  --> this will work if it is get request
            return redirect(safe_next_redirect(request))

            # Another method handling next redirect
            # pip install requests 

            # url = request.META.get('HTTP_REFERER')
            # try:
            #     query = requests.utils.urlparse(url).query
            #     params =dict(x.split('=') for x in query.split('&'))
            #     if 'next' in params:
            #         nextPage = params['next']
            #         return redirect(nextPage)
            # except:
            #     pass

            # return redirect('dashboard')

        else:
            messages.error(request, 'Invalid login credentials')
            return redirect('login')
    context = {}
    return render(request, 'account/login.html', context)


@login_required(login_url = 'login')
def logout(request):
    auth.logout(request)
    messages.success(request, 'You are logged out!')
    return redirect('login')


def activate(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = Account._default_manager.get(pk=uid)
    except(TypeError, ValueError, OverflowError, Account.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        messages.success(request, 'Congratulation! Your account is activate.')
        return redirect('login')
    else:
        messages.error(request, 'Invalid activation link')
        return redirect('register')

@login_required(login_url = 'login')
def dashboard(request):
    context = {}
    return render(request, 'account/dashboard.html', context)


def forgotpassword(request):
    if request.method == 'POST':
        email = request.POST['email']
        if Account.objects.filter(email=email).exists():
            user = Account.objects.get(email__exact=email)

            # Reset password email
            current_site = get_current_site(request)
            main_subject = 'Reset your password'
            message = render_to_string('account/password_reset_email.html', {
                'user': user,
                'domain': current_site,
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token': default_token_generator.make_token(user),
            })
            to_email = email
            send_email = EmailMessage(main_subject, message, to=[to_email])
            send_email.send()

            return redirect('/account/forgotpassword/?command=reset&email='+email)
        else:
            messages.error(request, "Account doesn't exist")
    context = {}
    return render(request, 'account/forgotpassword.html', context)


def resetpasswordvalidate(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = Account._default_manager.get(pk=uid)
    except(TypeError, ValueError, OverflowError, Account.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        request.session['uid'] = uid
        return redirect('resetpassword')
    else:
        messages.error(request, 'The link has been expired.')
        return redirect('login')

def resetpassword(request):
    if request.method == 'POST':
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']

        if password == confirm_password:
            uid = request.session.get('uid')
            user = Account.objects.get(pk=uid)
            user.set_password(password)
            user.save()

            messages.success(request, 'Password reset is successful!')
            return redirect('login')
        else:
            messages.error(request, 'Passwords do not match!S')
            return redirect('resetpassword')
        
    return render(request, 'account/resetpassword.html')




