from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, get_user_model
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .forms import UserRegistrationForm, UserLoginForm, ProfileUpdateForm, PasswordResetRequestForm
from activity.utils import log_activity
from django.db import models

User = get_user_model()

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to TaskPulse, {user.username}! Your account has been created.")
            log_activity(user, "REGISTER", "User registered a new account")
            
            pending_token = request.session.pop('pending_invite_token', None)
            if pending_token:
                return redirect('accept_invite', token=pending_token)
                
            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)
            return redirect('dashboard')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error)
    else:
        form = UserRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            
            # Support login via email or username (case-insensitive for email)
            user_obj = User.objects.filter(models.Q(username=username) | models.Q(email__iexact=username)).first()
            if user_obj:
                username = user_obj.username
            
            user = authenticate(username=username, password=password)
            if user is not None:
                if user.is_blocked:
                    messages.error(request, "Your account has been suspended by an administrator.")
                    return render(request, 'accounts/login.html', {'form': form})
                
                login(request, user)
                messages.success(request, f"Welcome back, {user.full_name_or_username}!")
                log_activity(user, "LOGIN", "User logged in")
                
                pending_token = request.session.pop('pending_invite_token', None)
                if pending_token:
                    return redirect('accept_invite', token=pending_token)
                    
                next_url = request.GET.get('next', 'dashboard')
                return redirect(next_url)
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid credentials entered.")
    else:
        form = UserLoginForm()
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    log_activity(request.user, "LOGOUT", "User logged out")
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


@login_required
def profile_view(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated successfully.")
            log_activity(request.user, "UPDATE_PROFILE", "User updated profile information")
            return redirect('profile')
    else:
        form = ProfileUpdateForm(instance=profile)
    
    return render(request, 'accounts/profile.html', {
        'form': form,
        'profile': profile
    })


def password_reset_view(request):
    if request.method == 'POST':
        form = PasswordResetRequestForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            user = User.objects.filter(email=email).first()
            if user:
                # Mock email sending notification
                messages.success(request, f"Password reset instructions sent to {email}.")
            else:
                messages.info(request, "If that email exists in our system, reset instructions have been sent.")
            return redirect('login')
    else:
        form = PasswordResetRequestForm()
    return render(request, 'accounts/password_reset.html', {'form': form})


@login_required
@require_POST
def toggle_theme_view(request):
    theme = request.POST.get('theme', 'dark')
    if theme in ['light', 'dark']:
        profile = request.user.profile
        profile.theme_preference = theme
        profile.save()
        return JsonResponse({'status': 'success', 'theme': theme})
    return JsonResponse({'status': 'error', 'message': 'Invalid theme option'}, status=400)


@login_required
@user_passes_test(lambda u: u.is_staff or u.is_superuser)
def admin_users_list_view(request):
    users = User.objects.all().select_related('profile').order_by('-date_joined')
    return render(request, 'admin_custom/admin_panel.html', {'users_list': users})


@login_required
@user_passes_test(lambda u: u.is_staff or u.is_superuser)
@require_POST
def toggle_user_block_view(request, user_id):
    target_user = get_object_or_404(User, id=user_id)
    if target_user == request.user:
        return JsonResponse({'status': 'error', 'message': 'You cannot block your own account.'}, status=400)
    
    target_user.is_blocked = not target_user.is_blocked
    target_user.save()
    status_str = "blocked" if target_user.is_blocked else "unblocked"
    log_activity(request.user, "ADMIN_ACTION", f"Admin {status_str} user {target_user.username}")
    return JsonResponse({'status': 'success', 'is_blocked': target_user.is_blocked, 'username': target_user.username})
