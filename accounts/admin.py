from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'is_verified', 'is_demo', 'date_joined')
    list_filter = ('role', 'is_verified', 'is_demo')
    search_fields = ('username', 'email')
    
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('role', 'phone', 'address', 'latitude', 'longitude', 'is_verified', 'is_demo')}),
    )

admin.site.register(User, CustomUserAdmin)
