from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.db.models import Q, Avg, Count
from django.conf import settings
from django.views.decorators.http import require_http_methods
from django.core.mail import send_mail
from django.core.paginator import Paginator
import stripe

from .models import (
    Category, Product, Review, CartItem, Order, OrderItem, Payment
)

if settings.STRIPE_SECRET_KEY:
    stripe.api_key = settings.STRIPE_SECRET_KEY


# Authentication Views
@require_http_methods(["GET", "POST"])
def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    form = UserCreationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Account created successfully! You are now logged in.")
        return redirect('home')
    
    return render(request, 'store/register.html', {'form': form})


@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f"Welcome back, {user.username}!")
        next_url = request.GET.get('next', 'home')
        return redirect(next_url)
    elif request.method == 'POST':
        messages.error(request, "Invalid username or password.")
    
    return render(request, 'store/login.html', {'form': form})


@require_http_methods(["GET", "POST"])
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')


# Product Views
def home_view(request):
    # Featured products (recent products) - show all products, not just in stock
    featured_products = Product.objects.all().order_by('-created_at')[:8]
    
    # Top-rated products - show products with reviews, regardless of stock
    top_rated = Product.objects.annotate(
        avg_rating=Avg('reviews__rating'),
        review_count=Count('reviews')
    ).filter(
        review_count__gt=0
    ).order_by('-avg_rating')[:6]
    
    # Recommended products - if no top-rated, show popular or recent products
    if top_rated.exists():
        recommended_products = top_rated
    else:
        # Fallback to popular products or recent products
        recommended_products = Product.objects.annotate(
            review_count=Count('reviews')
        ).order_by('-review_count', '-created_at')[:6]
    
    # Popular products (most reviewed) - show all products
    popular_products = Product.objects.annotate(
        review_count=Count('reviews')
    ).order_by('-review_count')[:6]
    
    categories = Category.objects.all()[:6]
    
    context = {
        'featured_products': featured_products,
        'top_rated': top_rated,
        'recommended_products': recommended_products,
        'popular_products': popular_products,
        'categories': categories,
    }
    return render(request, 'store/home.html', context)


def product_list_view(request):
    # Show all products, not just those in stock
    products = Product.objects.all()
    categories = Category.objects.all()
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    # Category filter
    category_slug = request.GET.get('category', '')
    if category_slug:
        products = products.filter(category__slug=category_slug)
    
    # Sort
    sort_by = request.GET.get('sort', 'newest')
    if sort_by == 'price_low':
        products = products.order_by('price')
    elif sort_by == 'price_high':
        products = products.order_by('-price')
    elif sort_by == 'rating':
        products = products.annotate(
            avg_rating=Avg('reviews__rating')
        ).order_by('-avg_rating')
    else:
        products = products.order_by('-created_at')
    
    # Pagination - 12 products per page (4 columns × 3 rows)
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    context = {
        'products': page_obj,
        'categories': categories,
        'search_query': search_query,
        'selected_category': category_slug,
        'sort_by': sort_by,
    }
    return render(request, 'store/product_list.html', context)


def product_detail_view(request, pk):
    product = get_object_or_404(Product, pk=pk)
    reviews = product.reviews.filter(is_approved=True)
    
    # Similar products (same category, different product) - show all products
    similar_products = Product.objects.filter(
        category=product.category
    ).exclude(pk=product.pk)[:4]
    
    # User's review if exists
    user_review = None
    if request.user.is_authenticated:
        try:
            user_review = Review.objects.get(product=product, user=request.user)
        except Review.DoesNotExist:
            pass
    
    context = {
        'product': product,
        'reviews': reviews,
        'similar_products': similar_products,
        'user_review': user_review,
        'average_rating': product.get_average_rating(),
        'review_count': product.get_review_count(),
    }
    return render(request, 'store/product_detail.html', context)


@login_required
def add_review_view(request, pk):
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        rating = int(request.POST.get('rating'))
        comment = request.POST.get('comment')
        
        review, created = Review.objects.get_or_create(
            product=product,
            user=request.user,
            defaults={'rating': rating, 'comment': comment}
        )
        
        if not created:
            review.rating = rating
            review.comment = comment
            review.save()
            messages.success(request, 'Review updated successfully!')
        else:
            messages.success(request, 'Review added successfully!')
        
        return redirect('product_detail', pk=product.pk)
    
    return redirect('product_detail', pk=product.pk)


@login_required
def delete_review_view(request, pk):
    review = get_object_or_404(Review, pk=pk, user=request.user)
    product_pk = review.product.pk
    review.delete()
    messages.success(request, 'Review deleted successfully!')
    return redirect('product_detail', pk=product_pk)


# Cart Views
@login_required
def cart_view(request):
    cart_items = CartItem.objects.filter(user=request.user)
    total = sum(item.get_total_price() for item in cart_items)
    
    context = {
        'cart_items': cart_items,
        'total': total,
    }
    return render(request, 'store/cart.html', context)


@login_required
def add_to_cart_view(request, pk):
    product = get_object_or_404(Product, pk=pk)
    
    if product.stock <= 0:
        messages.error(request, 'This product is out of stock.')
        return redirect('product_detail', pk=pk)
    
    cart_item, created = CartItem.objects.get_or_create(
        user=request.user,
        product=product,
        defaults={'quantity': 1}
    )
    
    if not created:
        if cart_item.quantity < product.stock:
            cart_item.quantity += 1
            cart_item.save()
            messages.success(request, f'{product.name} added to cart!')
        else:
            messages.error(request, 'Not enough stock available.')
    else:
        messages.success(request, f'{product.name} added to cart!')
    
    return redirect('product_detail', pk=pk)


@login_required
def update_cart_view(request, pk):
    cart_item = get_object_or_404(CartItem, pk=pk, user=request.user)
    
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        
        if quantity <= 0:
            cart_item.delete()
            messages.success(request, 'Item removed from cart.')
        elif quantity > cart_item.product.stock:
            messages.error(request, 'Not enough stock available.')
        else:
            cart_item.quantity = quantity
            cart_item.save()
            messages.success(request, 'Cart updated!')
    
    return redirect('cart')


@login_required
def remove_from_cart_view(request, pk):
    cart_item = get_object_or_404(CartItem, pk=pk, user=request.user)
    cart_item.delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('cart')


# Checkout Views
@login_required
def checkout_view(request):
    cart_items = CartItem.objects.filter(user=request.user)
    
    if not cart_items.exists():
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart')
    
    # Check stock availability
    for item in cart_items:
        if item.quantity > item.product.stock:
            messages.error(request, f'{item.product.name} has insufficient stock.')
            return redirect('cart')
    
    total = sum(item.get_total_price() for item in cart_items)
    
    if request.method == 'POST':
        # Create order (but don't process payment or clear cart yet)
        order = Order.objects.create(
            user=request.user,
            total_amount=total,
            address=request.POST.get('address'),
            city=request.POST.get('city'),
            state=request.POST.get('state'),
            zip_code=request.POST.get('zip_code'),
            phone=request.POST.get('phone'),
            status='pending',  # Order is pending until payment is confirmed
        )
        
        # Create order items (but don't update stock yet)
        for cart_item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                quantity=cart_item.quantity,
                price=cart_item.product.price,
            )
        
        # Redirect to Stripe payment
        return redirect('payment', order_id=order.id)
    
    context = {
        'cart_items': cart_items,
        'total': total,
        'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY,
    }
    return render(request, 'store/checkout.html', context)


@login_required
def payment_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    # Check if payment already exists
    if hasattr(order, 'payment') and order.payment.status == 'completed':
        messages.info(request, 'Payment already processed for this order.')
        return redirect('order_confirmation', order_id=order.id)
    
    # Check if Stripe is configured
    stripe_secret_key = getattr(settings, 'STRIPE_SECRET_KEY', '')
    if not stripe_secret_key or not stripe_secret_key.strip():
        messages.error(
            request, 
            'Payment system is not configured. Please ensure Stripe keys are set in the .env file.'
        )
        return redirect('checkout')
    
    try:
        # Get order items for Stripe line items
        order_items = order.items.all()
        line_items = []
        
        for item in order_items:
            line_items.append({
                'price_data': {
                    'currency': 'usd',
                    'product_data': {
                        'name': item.product.name,
                        'description': item.product.description[:100] if item.product.description else '',
                    },
                    'unit_amount': int(item.price * 100),  # Convert to cents
                },
                'quantity': item.quantity,
            })
        
        # Create Stripe Checkout Session
        # Build success URL - Stripe will replace {CHECKOUT_SESSION_ID} with actual session ID
        # Use string concatenation to avoid f-string issues with curly braces
        base_success_url = request.build_absolute_uri(reverse('payment_success'))
        success_url = base_success_url + '?session_id={CHECKOUT_SESSION_ID}&order_id=' + str(order.id)
        
        base_cancel_url = request.build_absolute_uri(reverse('payment_cancel'))
        cancel_url = base_cancel_url + '?order_id=' + str(order.id)
        
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=line_items,
            mode='payment',
            success_url=success_url,
            cancel_url=cancel_url,
            metadata={
                'order_id': str(order.id),
                'user_id': str(request.user.id),
            },
            customer_email=request.user.email if request.user.email else None,
        )
        
        # Redirect to Stripe Checkout
        return redirect(checkout_session.url, code=303)
        
    except stripe.error.StripeError as e:
        messages.error(request, f'Payment error: {str(e)}')
        return redirect('checkout')
    except Exception as e:
        messages.error(request, f'An error occurred: {str(e)}')
        return redirect('checkout')


@login_required
def payment_success_view(request):
    session_id = request.GET.get('session_id', '').strip()
    order_id = request.GET.get('order_id', '').strip()
    
    # Validate session_id and order_id
    if not session_id or not order_id:
        messages.error(request, 'Invalid payment session. Missing session or order information.')
        return redirect('home')
    
    # Check if session_id is still the placeholder (Stripe didn't replace it)
    if session_id == '{CHECKOUT_SESSION_ID}' or session_id.startswith('{CHECKOUT') or session_id == '%7BCHECKOUT_SESSION_ID%7D':
        # Try to find session using order metadata as fallback
        try:
            order = get_object_or_404(Order, id=order_id, user=request.user)
            # If payment already exists, redirect to confirmation
            if hasattr(order, 'payment') and order.payment.status == 'completed':
                return redirect('order_confirmation', order_id=order.id)
            messages.error(request, 'Payment session error. Please contact support if payment was completed.')
        except:
            pass
        return redirect('home')
    
    try:
        # Get the order first
        order = get_object_or_404(Order, id=order_id, user=request.user)
        
        # Retrieve the Stripe Checkout Session
        session = stripe.checkout.Session.retrieve(session_id)
        
        # Verify the session metadata matches our order
        if session.metadata.get('order_id') != str(order.id):
            messages.error(request, 'Payment session does not match order. Please contact support.')
            return redirect('home')
        
        # Check if payment already processed
        if hasattr(order, 'payment') and order.payment.status == 'completed':
            return redirect('order_confirmation', order_id=order.id)
        
        # Verify payment was successful
        if session.payment_status == 'paid':
            # Create or update payment record
            payment, created = Payment.objects.get_or_create(
                order=order,
                defaults={
                    'stripe_payment_id': session.payment_intent if session.payment_intent else session_id,
                    'amount': order.total_amount,
                    'status': 'completed',
                }
            )
            
            if not created:
                payment.stripe_payment_id = session.payment_intent if session.payment_intent else session_id
                payment.status = 'completed'
                payment.save()
            
            # Update order status
            order.status = 'processing'
            order.save()
            
            # Update stock and clear cart
            cart_items = CartItem.objects.filter(user=request.user)
            for cart_item in cart_items:
                if cart_item.product in [item.product for item in order.items.all()]:
                    cart_item.product.stock -= cart_item.quantity
                    cart_item.product.save()
            
            # Clear cart
            cart_items.delete()
            
            messages.success(request, 'Payment successful! Your order has been confirmed.')
            return redirect('order_confirmation', order_id=order.id)
        else:
            messages.error(request, f'Payment was not completed. Status: {session.payment_status}. Please try again.')
            return redirect('checkout')
            
    except stripe.error.InvalidRequestError as e:
        # Handle invalid session ID (e.g., if {CHECKOUT_SESSION_ID} wasn't replaced)
        messages.error(request, f'Invalid payment session ID. Please contact support if payment was completed. Error: {str(e)}')
        # Try to get order from order_id and show it anyway if payment was already processed
        try:
            order = get_object_or_404(Order, id=order_id, user=request.user)
            if hasattr(order, 'payment') and order.payment.status == 'completed':
                return redirect('order_confirmation', order_id=order.id)
        except:
            pass
        return redirect('home')
    except stripe.error.StripeError as e:
        messages.error(request, f'Payment verification error: {str(e)}. Please contact support if payment was completed.')
        return redirect('checkout')
    except Exception as e:
        messages.error(request, f'An error occurred while processing payment: {str(e)}. Please contact support if payment was completed.')
        return redirect('checkout')


@login_required
def payment_cancel_view(request):
    order_id = request.GET.get('order_id')
    
    if order_id:
        try:
            order = get_object_or_404(Order, id=order_id, user=request.user)
            # Delete the order if payment was cancelled (optional - you might want to keep it)
            # For now, we'll just update status
            if order.status == 'pending' and not hasattr(order, 'payment'):
                order.status = 'cancelled'
                order.save()
                messages.info(request, 'Payment was cancelled. You can try again when ready.')
        except:
            pass
    
    return redirect('checkout')


@login_required
def order_confirmation_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'store/order_confirmation.html', {'order': order})


# Dashboard Views
@login_required
def dashboard_view(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')[:10]
    reviews = Review.objects.filter(user=request.user).order_by('-created_at')[:10]
    
    context = {
        'orders': orders,
        'reviews': reviews,
    }
    return render(request, 'store/dashboard.html', context)


# Static Pages
def about_view(request):
    return render(request, 'store/about.html')


@require_http_methods(["GET", "POST"])
def contact_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        if name and email and subject and message:
            # Format the message
            full_message = f"From: {name}\nEmail: {email}\n\nMessage:\n{message}"
            
            try:
                # Send email to admin
                send_mail(
                    subject=f"Contact Form: {subject}",
                    message=full_message,
                    from_email=settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else email,
                    recipient_list=['admin@example.com'],
                    fail_silently=False,
                )
                messages.success(request, "Thank you for contacting us! We'll get back to you soon.")
                return redirect('contact')
            except Exception as e:
                messages.error(request, "There was an error sending your message. Please try again later.")
        else:
            messages.error(request, "Please fill in all required fields.")
    
    return render(request, 'store/contact.html')

