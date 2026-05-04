from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from .forms import UserRegistrationForm, UserProfileForm, NGOProfileForm

def register_view(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            
            if user.role == 'ngo':
                from donations.models import NGO
                NGO.objects.create(
                    user=user,
                    organization_name=form.cleaned_data.get('organization_name'),
                    registration_no=form.cleaned_data.get('registration_no'),
                    service_area=form.cleaned_data.get('address'),
                    capacity=form.cleaned_data.get('capacity')
                )
                
            messages.success(request, "Registration successful! You can now log in.")
            return redirect('login')
    else:
        form = UserRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('home')

@login_required
def profile_view(request):
    user = request.user
    
    # Initialize forms
    p_form = UserProfileForm(instance=user)
    n_form = None
    if user.role == 'ngo':
        n_form = NGOProfileForm(instance=user.ngo)
        
    pw_form = PasswordChangeForm(user=user)
    
    categories = None
    user_subs = []
    if user.role in ['ngo', 'individual']:
        from donations.models import FoodCategory, AlertSubscription
        categories = FoodCategory.objects.all()
        user_subs = list(AlertSubscription.objects.filter(user=user, is_active=True).values_list('category_id', flat=True))
        # Add None manually if subscribed to all
        if AlertSubscription.objects.filter(user=user, category__isnull=True, is_active=True).exists():
            user_subs.append('all')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'update_profile':
            p_form = UserProfileForm(request.POST, request.FILES, instance=user)
            valid = p_form.is_valid()
            
            if user.role == 'ngo':
                n_form = NGOProfileForm(request.POST, instance=user.ngo)
                valid = valid and n_form.is_valid()
                if valid:
                    p_form.save()
                    n_form.save()
                    messages.success(request, 'Your profile has been updated!')
                    return redirect('profile')
            else:
                if valid:
                    p_form.save()
                    messages.success(request, 'Your profile has been updated!')
                    return redirect('profile')
                    
        elif action == 'change_password':
            pw_form = PasswordChangeForm(user=user, data=request.POST)
            if pw_form.is_valid():
                pw_form.save()
                # Keep user logged in after password change
                update_session_auth_hash(request, pw_form.user)
                messages.success(request, 'Your password was successfully updated!')
                return redirect('profile')
            else:
                messages.error(request, 'Please correct the error below.')
                
        elif action == 'update_alerts' and user.role in ['ngo', 'individual']:
            from donations.models import AlertSubscription
            AlertSubscription.objects.filter(user=user).update(is_active=False)
            sub_ids = request.POST.getlist('subscriptions')
            for cid in sub_ids:
                if cid == 'all':
                    AlertSubscription.objects.update_or_create(user=user, category=None, defaults={'is_active': True})
                else:
                    AlertSubscription.objects.update_or_create(user=user, category_id=cid, defaults={'is_active': True})
            messages.success(request, 'Alert preferences updated!')
            return redirect('profile')
                
    context = {
        'p_form': p_form,
        'n_form': n_form,
        'pw_form': pw_form,
        'categories': categories,
        'user_subs': user_subs
    }
    return render(request, 'accounts/profile.html', context)
