from django.contrib import admin
from .models import FoodCategory, Donation, DonationRequest, NGO

class DonationAdmin(admin.ModelAdmin):
    list_display = ('food_name', 'donor', 'quantity', 'status', 'expiry_time')
    list_filter = ('status', 'category')
    search_fields = ('food_name', 'donor__username')
    date_hierarchy = 'created_at'
    actions = ['mark_collected']

    @admin.action(description='Update status to collected')
    def mark_collected(self, request, queryset):
        queryset.update(status='collected')

class DonationRequestAdmin(admin.ModelAdmin):
    list_display = ('donation', 'requester', 'status', 'created_at')
    list_filter = ('status',)

class NGOAdmin(admin.ModelAdmin):
    list_display = ('organization_name', 'service_area', 'capacity', 'is_active')
    list_filter = ('is_active',)

class FoodCategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)

admin.site.register(Donation, DonationAdmin)
admin.site.register(DonationRequest, DonationRequestAdmin)
admin.site.register(NGO, NGOAdmin)
admin.site.register(FoodCategory, FoodCategoryAdmin)
