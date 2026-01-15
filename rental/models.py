from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings

class Product(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=1) 
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, unique=True)
    
    # Avoid reverse accessor clashes
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='customuser_set',
        blank=True,
        help_text='The groups this user belongs to.',
        verbose_name='groups'
    )
    
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='customuser_set_permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        verbose_name='user permissions'
    )

    def __str__(self):
        return self.username
    

class ToolItem(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='items')
    serial_number = models.CharField(max_length=50, unique=True)
    is_active = models.BooleanField(default=True) # If false, tool is broken/lost

    def __str__(self):
        return f"{self.product.name} ({self.serial_number})"

class Booking(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),   # Booked, not picked up
        ('ACTIVE', 'Active'),     # Picked up / In use
        ('COMPLETED', 'Completed'), # Returned
        ('CANCELLED', 'Cancelled'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    product = models.ForeignKey('Product', on_delete=models.CASCADE)
    tool_item = models.ForeignKey(ToolItem, on_delete=models.SET_NULL, null=True, blank=True, help_text="Specific tool assigned to this booking")
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    start_date = models.DateField()
    end_date = models.DateField()
    quantity = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product.name} booked by {self.user.username} ({self.status})"

