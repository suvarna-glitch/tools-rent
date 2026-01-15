from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('products/', views.products_list, name='products'),
    path('about/', views.about, name='about'),
    path('terms/', views.terms, name='terms'),
        

    # Admin panel routes
    path('dashboard/users-list/', views.admin_users_list, name='admin-users-list'),
    path('dashboard/rent-history/', views.admin_rent_history, name='admin-rent-history'),

    # API routes
    path('api/users/', views.users_list_api, name='api-users-list'),
    path('api/users/toggle/<int:user_id>/', views.toggle_user_status, name='api-toggle-user'),
    path('dashboard/products-list/', views.admin_products_list, name='admin-products-list'),
    path('dashboard/products/add/', views.add_product, name='add-product'),
    path('dashboard/products/edit/<int:pk>/', views.edit_product, name='edit-product'),
    path('dashboard/products/delete/<int:pk>/', views.delete_product, name='delete-product'),
    path('confirm/<int:product_id>/', views.confirm_booking, name='confirm-booking'),
    path('my-bookings/', views.my_bookings, name='my-bookings'),

]
