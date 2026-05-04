"""
donations/views.py — all views protected with RBAC decorators.
"""
import math
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.core.mail import send_mail
from django.db.models import Sum

from .models import Donation, DonationRequest, NGO, FoodCategory
from accounts.models import User
from accounts.decorators import donor_required, recipient_required, admin_required, login_and_any_role, volunteer_required
from .forms import DonationForm


# ─────────────────────────────────────────────
#  Public
# ─────────────────────────────────────────────

def home(request):
    """Public landing page with platform-wide statistics."""
    total_donations = Donation.objects.count()
    food_saved = (
        Donation.objects.filter(status='delivered')
        .aggregate(total=Sum('quantity'))['total'] or 0
    )
    active_ngos = NGO.objects.filter(is_active=True).count()
    return render(request, 'donations/home.html', {
        'total_donations': total_donations,
        'food_saved': food_saved,
        'active_ngos': active_ngos,
    })


# ─────────────────────────────────────────────
#  Helper (non-view)
# ─────────────────────────────────────────────

def notify_nearby_ngos(donation):
    """Email active NGOs within 10 km, and any user subscribed to this category."""
    emails = set()
    
    # 1. Nearby NGOs
    if donation.latitude is not None and donation.longitude is not None:
        ngos = NGO.objects.filter(is_active=True)
        for ngo in ngos:
            if ngo.user.latitude is not None and ngo.user.longitude is not None:
                dist = (
                    math.sqrt(
                        (donation.latitude - ngo.user.latitude) ** 2
                        + (donation.longitude - ngo.user.longitude) ** 2
                    ) * 111
                )
                if dist <= 10 and ngo.user.email:
                    emails.add(ngo.user.email)
                    
    # 2. Alert Subscribers (for this category or 'all')
    from .models import AlertSubscription
    subs = AlertSubscription.objects.filter(is_active=True)
    for sub in subs:
        if sub.user.email and (sub.category is None or sub.category == donation.category):
            emails.add(sub.user.email)

    if emails:
        send_mail(
            "New Food Donation Available - SaveBite",
            f"A new donation of '{donation.food_name}' ({donation.quantity} kg) "
            f"is available. Log in to SaveBite to request it.",
            None,
            list(emails),
            fail_silently=True,
        )


# ─────────────────────────────────────────────
#  Donor-only views
# ─────────────────────────────────────────────

@donor_required
def donate_food(request):
    """RBAC: donor only — create a new food donation."""
    if request.method == 'POST':
        form = DonationForm(request.POST, request.FILES)
        if form.is_valid():
            donation = form.save(commit=False)
            donation.donor = request.user
            donation.save()
            notify_nearby_ngos(donation)
            messages.success(request, "✅ Donation listed successfully! Nearby NGOs have been notified.")
            return redirect('dashboard')
    else:
        form = DonationForm()
    return render(request, 'donations/donate.html', {'form': form})


@donor_required
def approve_request(request, pk):
    """RBAC: donor only — approve a pending request for their donation."""
    req = get_object_or_404(DonationRequest, pk=pk)
    if req.donation.donor != request.user:
        messages.error(request, "⛔ You can only approve requests for your own donations.")
        return redirect('dashboard')
    if request.method == 'POST':
        req.status = 'approved'
        req.save()
        req.donation.status = 'matched'
        req.donation.save()
        # Reject all other pending requests for the same donation
        DonationRequest.objects.filter(
            donation=req.donation, status='pending'
        ).exclude(pk=pk).update(status='rejected')
        if req.requester.email:
            send_mail(
                "Donation Request Approved - SaveBite",
                f"Great news! Your request for '{req.donation.food_name}' has been approved. "
                f"Please contact the donor for pickup details.",
                None,
                [req.requester.email],
                fail_silently=True,
            )
        messages.success(request, f"✅ Request from {req.requester.username} approved.")
    return redirect('donation_detail', pk=req.donation.pk)

@login_required
def download_certificate(request):
    """Generate a PDF certificate for the donor based on their badge."""
    from .models import DonorBadge
    try:
        badge = DonorBadge.objects.get(user=request.user)
    except DonorBadge.DoesNotExist:
        messages.error(request, 'You need to donate food before downloading a certificate.')
        return redirect('dashboard')
        
    if badge.total_kg == 0:
        messages.error(request, 'You need to have completed donations (Status: Delivered) to get a certificate.')
        return redirect('dashboard')
        
    from django.http import FileResponse
    import io
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    from reportlab.lib import colors
    
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Draw border
    p.setStrokeColor(colors.HexColor('#2d6a4f'))
    p.setLineWidth(10)
    p.rect(20, 20, width - 40, height - 40)
    
    p.setFont("Helvetica-Bold", 36)
    p.setFillColor(colors.HexColor('#2d6a4f'))
    p.drawCentredString(width/2, height - 150, "Certificate of Impact")
    
    p.setFont("Helvetica", 16)
    p.setFillColor(colors.black)
    p.drawCentredString(width/2, height - 220, "This is proudly presented to")
    
    p.setFont("Helvetica-Bold", 28)
    p.drawCentredString(width/2, height - 280, f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username)
    
    p.setFont("Helvetica", 16)
    p.drawCentredString(width/2, height - 340, "For outstanding contribution to the community.")
    p.drawCentredString(width/2, height - 380, "Total Food Saved:")
    
    p.setFont("Helvetica-Bold", 24)
    p.setFillColor(colors.HexColor('#f59e0b'))
    p.drawCentredString(width/2, height - 420, f"{badge.total_kg} kg")
    
    p.setFont("Helvetica", 18)
    p.setFillColor(colors.black)
    p.drawCentredString(width/2, height - 480, f"Badge Tier: {badge.get_tier()}")
    
    p.setFont("Helvetica-Oblique", 12)
    p.drawCentredString(width/2, height - 600, "Presented by SaveBite")
    
    p.showPage()
    p.save()
    
    buffer.seek(0)
    return FileResponse(buffer, as_attachment=True, filename='SaveBite_Certificate.pdf')


# ─────────────────────────────────────────────
#  Recipient-only views
# ─────────────────────────────────────────────

@recipient_required
def request_donation(request, pk):
    """RBAC: recipient only — submit a request for a pending donation."""
    donation = get_object_or_404(Donation, pk=pk, status='pending')
    if request.method == 'POST':
        message_text = request.POST.get('message', '').strip()
        if not message_text:
            messages.error(request, "Please provide a message to the donor.")
            return redirect('donation_detail', pk=pk)
        # Prevent duplicate requests
        if DonationRequest.objects.filter(donation=donation, requester=request.user).exists():
            messages.warning(request, "⚠️ You have already requested this donation.")
            return redirect('browse_donations')
        DonationRequest.objects.create(
            donation=donation,
            requester=request.user,
            message=message_text,
        )
        if donation.donor.email:
            send_mail(
                "New Request for Your Donation - SaveBite",
                f"{request.user.username} has requested your donation of '{donation.food_name}'. "
                f"Log in to SaveBite to review and approve it.",
                None,
                [donation.donor.email],
                fail_silently=True,
            )
        messages.success(request, "📨 Request submitted! The donor will be notified.")
        return redirect('browse_donations')
    return redirect('donation_detail', pk=pk)


# ─────────────────────────────────────────────
#  Admin-only views
# ─────────────────────────────────────────────

@admin_required
def admin_panel(request):
    """RBAC: admin/superuser only — full platform oversight."""
    from django.db.models import Count
    total_users = User.objects.count()
    total_donors = User.objects.filter(role='donor').count()
    total_recipients = User.objects.filter(role__in=['ngo', 'individual']).count()
    total_volunteers = User.objects.filter(role='volunteer').count()
    total_donations = Donation.objects.count()
    food_saved = (
        Donation.objects.filter(status='delivered')
        .aggregate(total=Sum('quantity'))['total'] or 0
    )
    active_ngos = NGO.objects.filter(is_active=True).count()
    pending_requests = DonationRequest.objects.filter(status='pending').count()

    status_filter = request.GET.get('status')
    donations = Donation.objects.select_related('donor', 'category').order_by('-id')
    if status_filter:
        donations = donations.filter(status=status_filter)

    recent_requests = (
        DonationRequest.objects.select_related('donation', 'requester')
        .order_by('-created_at')[:10]
    )

    return render(request, 'donations/admin_panel.html', {
        'total_users': total_users,
        'total_donors': total_donors,
        'total_recipients': total_recipients,
        'total_volunteers': total_volunteers,
        'total_donations': total_donations,
        'food_saved': food_saved,
        'active_ngos': active_ngos,
        'pending_requests': pending_requests,
        'donations': donations,
        'recent_requests': recent_requests,
    })


# ─────────────────────────────────────────────
#  Shared authenticated views (any role)
# ─────────────────────────────────────────────

@login_required
def browse_donations(request):
    """Any authenticated user may browse available donations."""
    donations = (
        Donation.objects.filter(status='pending', expiry_time__gt=timezone.now())
        .select_related('donor', 'category')
        .order_by('expiry_time')
    )
    category_id = request.GET.get('category')
    min_qty = request.GET.get('min_qty')
    if category_id:
        donations = donations.filter(category_id=category_id)
    if min_qty:
        try:
            donations = donations.filter(quantity__gte=int(min_qty))
        except ValueError:
            pass
    categories = FoodCategory.objects.all()
    return render(request, 'donations/browse.html', {
        'donations': donations,
        'categories': categories,
    })


@login_required
def donation_detail(request, pk):
    """Any authenticated user may view donation detail."""
    donation = get_object_or_404(Donation, pk=pk)
    requests_qs = None
    if request.user == donation.donor:
        requests_qs = donation.requests.select_related('requester').all()
    approved_request = None
    if donation.status != 'pending':
        approved_request = donation.requests.filter(status='approved').first()
        
    return render(request, 'donations/detail.html', {
        'donation': donation,
        'requests': requests_qs,
        'approved_request': approved_request,
    })


@login_required
def dashboard(request):
    """Role-based dashboard: different data for donor / recipient / admin."""
    user = request.user

    # Superusers and admin-role users both go to admin panel
    if user.is_superuser or user.role == 'admin':
        return redirect('admin_panel')

    if user.role == 'donor':
        donations = user.donations.select_related('category').all()
        active_count = donations.filter(status__in=['pending', 'matched', 'in_transit']).count()
        from .models import DonorBadge
        badge, _ = DonorBadge.objects.get_or_create(user=user)
        return render(request, 'donations/dashboard.html', {'donations': donations, 'badge': badge, 'active_count': active_count})

    elif user.role in ['ngo', 'individual']:
        available_count = Donation.objects.filter(
            status='pending', expiry_time__gt=timezone.now()
        ).count()
        user_requests = (
            user.requests.select_related('donation__donor', 'donation__category').all()
        )
        return render(request, 'donations/dashboard.html', {
            'available_count': available_count,
            'user_requests': user_requests,
        })
        
    elif user.role == 'volunteer':
        available_pickups = Donation.objects.filter(status='matched').select_related('donor', 'category')
        my_deliveries = user.deliveries.exclude(status='delivered').select_related('donor', 'category')
        return render(request, 'donations/dashboard.html', {
            'available_pickups': available_pickups,
            'my_deliveries': my_deliveries,
        })

    return render(request, 'donations/dashboard.html')

# ─────────────────────────────────────────────
#  Volunteer-only views
# ─────────────────────────────────────────────

@volunteer_required
def claim_delivery(request, pk):
    """RBAC: volunteer only — claim a matched donation for delivery."""
    donation = get_object_or_404(Donation, pk=pk)
    
    if donation.status != 'matched':
        messages.error(request, "This donation is no longer available for pickup.")
        return redirect('dashboard')
        
    if request.method == 'POST':
        donation.volunteer = request.user
        donation.status = 'in_transit'
        donation.save()
        
        # Send Email Alerts
        recipient_request = donation.requests.filter(status='approved').first()
        recipient_email = recipient_request.requester.email if recipient_request and recipient_request.requester.email else None
        donor_email = donation.donor.email if donation.donor.email else None
        
        if donor_email:
            send_mail(
                "Your donation pickup is scheduled!",
                f"Great news! Your donation '{donation.food_name}' has been claimed by volunteer {request.user.first_name or request.user.username}. They will pick it up shortly and their phone is {request.user.phone}.",
                None,
                [donor_email],
                fail_silently=True,
            )
        if recipient_email:
            send_mail(
                "Your food is arriving soon!",
                f"Your approved food request '{donation.food_name}' is on its way to you! Volunteer {request.user.first_name or request.user.username} is handling the delivery. Phone: {request.user.phone}.",
                None,
                [recipient_email],
                fail_silently=True,
            )
            
        messages.success(request, f"✅ You claimed delivery for '{donation.food_name}'. Email alerts sent.")
    return redirect('dashboard')

@volunteer_required
def update_delivery_status(request, pk):
    """RBAC: volunteer only — update delivery status."""
    donation = get_object_or_404(Donation, pk=pk, volunteer=request.user)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ['delivered'] and donation.status != 'delivered':
            donation.status = new_status
            donation.save()
            
            # Badge gamification
            from .models import DonorBadge
            badge, _ = DonorBadge.objects.get_or_create(user=donation.donor)
            badge.total_kg += donation.quantity
            badge.save()
            
            # Email alerts to donor and recipient after delivery
            recipient_request = donation.requests.filter(status='approved').first()
            recipient_email = recipient_request.requester.email if recipient_request and recipient_request.requester.email else None
            donor_email = donation.donor.email if donation.donor.email else None
            
            if donor_email:
                send_mail(
                    "✨ Delivery Completed! - SaveBite",
                    f"Great news! Your donation '{donation.food_name}' ({donation.quantity} kg) has been successfully delivered to the recipient. Thank you for your generosity!",
                    None,
                    [donor_email],
                    fail_silently=True,
                )
            if recipient_email:
                send_mail(
                    "🍽️ Your food has arrived! - SaveBite",
                    f"Your requested food '{donation.food_name}' ({donation.quantity} kg) has been marked as delivered by the volunteer. We hope it helps!",
                    None,
                    [recipient_email],
                    fail_silently=True,
                )
                
            messages.success(request, f"📦 Delivery for '{donation.food_name}' marked as delivered! Donor and recipient have been notified.")
    return redirect('dashboard')

@volunteer_required
def cancel_delivery(request, pk):
    """RBAC: volunteer only — cancel a claimed delivery."""
    donation = get_object_or_404(Donation, pk=pk, volunteer=request.user)
    if request.method == 'POST':
        donation.volunteer = None
        donation.status = 'matched'
        donation.save()
        messages.warning(request, f"🚫 Delivery for '{donation.food_name}' was cancelled and returned to pool.")
    return redirect('dashboard')
