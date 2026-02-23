from django.db import models
from django.contrib.auth.models import User

# 1. User Management (Extending default User with Profile)
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone_number = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.username

# 2. Customer Management
class Customer(models.Model):
    name = models.CharField(max_length=100)
    contact_details = models.CharField(max_length=100)
    address = models.TextField()
    # Adding a created_at for sorting/management
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

# 4. Milk Category Management (Category Table)
class MilkCategory(models.Model):
    name = models.CharField(max_length=50) # e.g., Cow Milk, Buffalo Milk, Ghee
    price_per_liter = models.DecimalField(max_digits=10, decimal_places=2)
    fat_content = models.DecimalField(max_digits=5, decimal_places=2, help_text="Percentage")
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return self.name

# 3. Milk Quantity Tracking (Deliveries)
class Delivery(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='deliveries')
    category = models.ForeignKey(MilkCategory, on_delete=models.CASCADE, related_name='deliveries')
    delivery_date = models.DateField()
    quantity = models.DecimalField(max_digits=10, decimal_places=2, help_text="Quantity in liters")
    price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    class Meta:
        ordering = ['-delivery_date']

    def save(self, *args, **kwargs):
        # Calculate price based on category price if not provided
        if not self.price and self.category:
            self.price = self.quantity * self.category.price_per_liter
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.customer.name} - {self.delivery_date}"

# 5. Subscription Management
class Subscription(models.Model):
    FREQUENCY_CHOICES = [
        ('daily', 'Daily'),
        ('alternate', 'Alternate Days'),
        ('weekly', 'Weekly'),
    ]
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('cancelled', 'Cancelled'),
    ]

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='subscriptions')
    category = models.ForeignKey(MilkCategory, on_delete=models.CASCADE, related_name='subscriptions')
    quantity_per_delivery = models.DecimalField(max_digits=10, decimal_places=2)
    frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES, default='daily')
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')

    def __str__(self):
        return f"{self.customer.name} - {self.category.name} ({self.status})"
