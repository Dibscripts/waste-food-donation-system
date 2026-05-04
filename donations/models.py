from django.db import models
from django.utils import timezone
from accounts.models import User

class FoodCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Donation(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('matched', 'Matched'),
        ('in_transit', 'In Transit'),
        ('delivered', 'Delivered'),
        ('expired', 'Expired'),
    )
    donor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='donations')
    volunteer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='deliveries')
    category = models.ForeignKey(FoodCategory, on_delete=models.SET_NULL, null=True)
    image = models.ImageField(upload_to='donations/', blank=True, null=True)
    food_name = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField()
    prepared_at = models.DateTimeField()
    expiry_time = models.DateTimeField()
    pickup_address = models.TextField()
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def is_expired(self):
        return timezone.now() > self.expiry_time

    def __str__(self):
        return f"{self.food_name} by {self.donor.username}"

class DonationRequest(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )
    donation = models.ForeignKey(Donation, on_delete=models.CASCADE, related_name='requests')
    requester = models.ForeignKey(User, on_delete=models.CASCADE, related_name='requests')
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Request by {self.requester.username} for {self.donation.food_name}"

class NGO(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    organization_name = models.CharField(max_length=200)
    registration_no = models.CharField(max_length=100, unique=True)
    service_area = models.CharField(max_length=200)
    capacity = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.organization_name

class AlertSubscription(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='alert_subscriptions')
    category = models.ForeignKey(FoodCategory, on_delete=models.CASCADE, null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        cat_name = self.category.name if self.category else "All Categories"
        return f"{self.user.username} - {cat_name}"

class DonorBadge(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='badge')
    total_kg = models.IntegerField(default=0)

    def get_tier(self):
        if self.total_kg >= 1000: return "Legend"
        if self.total_kg >= 200: return "Hero"
        if self.total_kg >= 50: return "Saver"
        if self.total_kg > 0: return "Starter"
        return "Newcomer"

    def __str__(self):
        return f"{self.user.username} - {self.get_tier()}"

