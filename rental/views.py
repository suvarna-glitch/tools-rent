from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from .forms import CustomSignupForm, CustomLoginForm
from .models import CustomUser
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Product
from .forms import ProductForm
from django.shortcuts import get_object_or_404
from django.core.paginator import Paginator
from datetime import date, timedelta
from .models import Booking
from django.urls import reverse

# Home
def home(request):
    return render(request, 'rental/home.html')

# Aboutus
def about(request):
    return render(request, 'rental/about.html')

# terms and conditions
def terms(request):
    return render(request, 'rental/terms.html')


# Signup
def signup_view(request):
    if request.method == 'POST':
        form = CustomSignupForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            phone = form.cleaned_data['phone']

            if CustomUser.objects.filter(email=email).exists() or CustomUser.objects.filter(phone=phone).exists():
                messages.error(request, "User already exists with this email or phone!")
                return redirect('signup')

            user = form.save(commit=False)
            user.username = email  # use email as username internally
            user.save()
            login(request, user)
            messages.success(request, "Signup successful! 🎉")
            return redirect('home')
    else:
        form = CustomSignupForm()
    return render(request, 'rental/signup.html', {'form': form})


# Login
def login_view(request):
    if request.method == 'POST':
        form = CustomLoginForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data['user']
            login(request, user)
            messages.success(request, "Login successful! 🎉")
            return redirect('home')
        else:
            messages.error(request, "Invalid email or password.")
    else:
        form = CustomLoginForm()
    return render(request, 'rental/login.html', {'form': form})


# Logout
def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('home')


# # Products
# @login_required
# def products_list(request):
#     return render(request, 'rental/products.html')

# Superuser decorator
def superuser_required(view_func):
    return user_passes_test(lambda u: u.is_superuser)(view_func)


# Admin pages
@superuser_required
def admin_users_list(request):
    return render(request, 'rental/admin_users.html')


@superuser_required
def admin_products_list(request):
    return render(request, 'rental/admin_products.html')


@superuser_required
def admin_rent_history(request):
    return render(request, 'rental/admin_rent_history.html')


# API: List Users
@login_required
@superuser_required
def users_list_api(request):
    users = CustomUser.objects.exclude(is_superuser=True)
    data = [{
        'id': u.id,
        'first_name': u.first_name,
        'last_name': u.last_name,
        'email': u.email,
        'phone': u.phone,
        'is_active': u.is_active
    } for u in users]
    return JsonResponse({'users': data})


# API: Toggle user status
@login_required
@superuser_required
@require_POST
def toggle_user_status(request, user_id):
    try:
        user = CustomUser.objects.get(id=user_id)
        if user.is_superuser:
            return JsonResponse({'error': 'Cannot modify superuser'}, status=400)
        user.is_active = not user.is_active
        user.save()
        return JsonResponse({'success': True, 'new_status': user.is_active})
    except CustomUser.DoesNotExist:
        return JsonResponse({'error': 'User not found'}, status=404)
    
    
    
# products

@superuser_required
# def admin_products_list(request):
#     products = Product.objects.all()
#     return render(request, 'rental/admin_products.html', {'products': products})
def admin_products_list(request):
    query = request.GET.get('q', '')
    products = Product.objects.all()

    if query:
        products = products.filter(name__icontains=query)

    # Pagination setup (5 products per page)
    paginator = Paginator(products, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'rental/admin_products.html', {
        'page_obj': page_obj,
        'query': query,
    })


@superuser_required
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Product added successfully!")
            return redirect('admin-products-list')
    else:
        form = ProductForm()
    return render(request, 'rental/add_product.html', {'form': form})


@superuser_required
def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "Product updated successfully!")
            return redirect('admin-products-list')
    else:
        form = ProductForm(instance=product)
    return render(request, 'rental/edit_product.html', {'form': form, 'product': product})


@superuser_required
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.delete()
    messages.success(request, "Product deleted successfully!")
    return redirect('admin-products-list')


@login_required
def products_list(request):
    today = date.today()
    tomorrow = today + timedelta(days=1)

    if not request.GET.get('start_date') or not request.GET.get('end_date'):
        products_url = reverse('products')
        return redirect(f"{products_url}?start_date={today.isoformat()}&end_date={tomorrow.isoformat()}")

    start_date = date.fromisoformat(request.GET.get('start_date'))
    end_date = date.fromisoformat(request.GET.get('end_date'))

    products = Product.objects.all()
    available_products = []

    for product in products:
        overlapping = Booking.objects.filter(
            product=product,
            start_date__lte=end_date,
            end_date__gte=start_date
        )
        total_booked = sum(b.quantity for b in overlapping)
        product.available_stock = max(product.stock - total_booked, 0)
        available_products.append(product)

    return render(request, 'rental/products.html', {
        'products': available_products,
        'start_date': start_date,
        'end_date': end_date,
    })




@login_required
def confirm_booking(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    start_date_str = request.GET.get('start_date')
    end_date_str = request.GET.get('end_date')
    total_amount_str = request.GET.get('total') 

    if not start_date_str or not end_date_str:
        messages.error(request, "Please select valid dates.")
        return redirect('products-list')

    start_date = date.fromisoformat(start_date_str)
    end_date = date.fromisoformat(end_date_str)
    total_days = (end_date - start_date).days
    
    # If total amount was passed from JS, use it; otherwise, calculate again
    total_amount = float(total_amount_str) if total_amount_str else total_days * float(product.price_per_day)

    

    # For now: save a booking directly with quantity 1
    Booking.objects.create(
        user=request.user,
        product=product,
        start_date=start_date,
        end_date=end_date,
        quantity=1,
        total_amount=total_amount
    )

    return render(request, 'rental/confirm.html', {
        'product': product,
        'start_date': start_date,
        'end_date': end_date,
        'total_days': total_days,
        'total_price': total_amount
    })
    
    
@superuser_required
def admin_rent_history(request):
    from datetime import date

    # Fixed wide date range — covers everything
    start_date = date(2022, 1, 1)
    end_date = date(3022, 1, 1)

    # Get all bookings within this range
    bookings = Booking.objects.filter(
        start_date__gte=start_date,
        end_date__lte=end_date
    ).order_by('-created_at')

    # Pagination (10 bookings per page)
    from django.core.paginator import Paginator
    paginator = Paginator(bookings, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'rental/admin_rent_history.html', {
        'page_obj': page_obj,
        'start_date': start_date,
        'end_date': end_date,
    })

    
def home(request):
    products = Product.objects.all()[:10]  # Limit to first 10 products
    today = date.today()
    tomorrow = today + timedelta(days=1)
    return render(request, 'rental/home.html', {
        'products': products,
        'today': today,
        'tomorrow': tomorrow
    })
    


@login_required
def my_bookings(request):
    today = date.today()
    bookings = Booking.objects.filter(user=request.user).order_by('-start_date')

    booking_data = []
    for b in bookings:
        status = "Completed" if b.end_date < today else "Active"
        booking_data.append({
            "product": b.product.name,
            "start_date": b.start_date,
            "end_date": b.end_date,
            "quantity": b.quantity,
            "total_amount": b.total_amount,
            "status": status
        })

    return render(request, 'rental/my_bookings.html', {"bookings": booking_data})
