from django.urls import path
from . import views
from . import api_views

urlpatterns = [
    path('', views.home, name='home'),
    path('donate/', views.donate_food, name='donate'),
    path('browse/', views.browse_donations, name='browse_donations'),
    path('donation/<int:pk>/', views.donation_detail, name='donation_detail'),
    path('request/<int:pk>/', views.request_donation, name='request_donation'),
    path('approve/<int:pk>/', views.approve_request, name='approve_request'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('admin-panel/', views.admin_panel, name='admin_panel'),
    path('claim-delivery/<int:pk>/', views.claim_delivery, name='claim_delivery'),
    path('update-delivery/<int:pk>/', views.update_delivery_status, name='update_delivery_status'),
    path('cancel-delivery/<int:pk>/', views.cancel_delivery, name='cancel_delivery'),
    path('api/predict-surplus/', api_views.api_predict, name='api_predict'),
    path('download-certificate/', views.download_certificate, name='download_certificate'),
]
