import requests
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import Group, User
from django.http import JsonResponse, HttpResponse
from django.shortcuts import redirect, render, get_object_or_404
from django.contrib.sessions.models import Session
from rest_framework_simplejwt.tokens import AccessToken

from .forms import SignUpForm
from .models import UserStatus


# ✅ SIGNUP VIEW (Normal User Registration)
def signup(request):
    if request.user.is_authenticated:
        return redirect('core:home')

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.groups.add(Group.objects.get_or_create(name='User')[0])
            UserStatus.objects.get_or_create(user=user)
            login(request, user)
            messages.success(request, '✅ Account created successfully!')
            return redirect('core:home')
    else:
        form = SignUpForm()
    return render(request, 'accounts/signup.html', {'form': form})


# ✅ Helper — Check if Admin
def is_admin(user):
    return user.is_superuser or user.groups.filter(name='Admin').exists()


# ✅ JWT LOGIN (Admin only)
def jwt_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        # 🔹 Request JWT tokens from API
        res = requests.post('http://127.0.0.1:8000/api/token/', data={
            'username': username,
            'password': password
        })

        if res.status_code == 200:
            tokens = res.json()
            user = User.objects.filter(username=username).first()

            # 🛑 Allow only Admin users to use JWT login
            if not user or not is_admin(user):
                messages.error(request, "Access Denied ❌ — Only Admins can use JWT Login.")
                return redirect('accounts:jwt_login')

            # ✅ Save tokens in session
            request.session['access_token'] = tokens['access']
            request.session['refresh_token'] = tokens['refresh']

            login(request, user)  # Log the admin into Django session too
            messages.success(request, f'Welcome {username}! ✅ Logged in via JWT.')
            return redirect('accounts:assign_role')

        else:
            messages.error(request, 'Invalid username or password ❌')

    return render(request, 'accounts/jwt_login.html')


# ✅ JWT LOGOUT (Clear Session + Tokens)
def jwt_logout(request):
    request.session.pop('access_token', None)
    request.session.pop('refresh_token', None)
    logout(request)
    messages.info(request, "Logged out successfully.")
    return redirect('accounts:jwt_login')


# ✅ Verify JWT Token Function (Helper)
def verify_jwt_session(request):
    """Ensures valid JWT token is present in session"""
    token = request.session.get('access_token')
    if not token:
        messages.error(request, "Please login again using JWT.")
        return False

    try:
        AccessToken(token)
        return True
    except Exception:
        messages.error(request, "Session expired! Please login again.")
        return False


# ✅ ASSIGN ROLE (Admin Only + JWT Verification)
@login_required
@user_passes_test(is_admin)
def assign_role(request):
    # 🛡️ Verify JWT Token
    if not verify_jwt_session(request):
        return redirect('accounts:jwt_login')

    # Exclude current logged-in admin
    users = User.objects.exclude(id=request.user.id).order_by('username')
    groups = Group.objects.all().order_by('name')

    # Ensure all users have a status record
    for u in users:
        UserStatus.objects.get_or_create(user=u)

    # 📊 Stats
    total_users = users.count()
    admin_count = User.objects.filter(groups__name='Admin').exclude(id=request.user.id).count()
    manager_count = User.objects.filter(groups__name='Manager').count()
    user_count = User.objects.filter(groups__name='User').count()

    # 🔄 Change role via AJAX
    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        group_name = request.POST.get('group_name')

        if user_id and group_name:
            user = get_object_or_404(User, pk=user_id)
            group, _ = Group.objects.get_or_create(name=group_name)
            user.groups.clear()
            user.groups.add(group)
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return HttpResponse(status=200)

    # 🎨 Render manage roles page
    return render(request, 'accounts/assign_role.html', {
        'users': users,
        'groups': groups,
        'total_users': total_users,
        'admin_count': admin_count,
        'manager_count': manager_count,
        'user_count': user_count,
    })


# ✅ ADD USER (Admin Only + JWT Verification)
@login_required
@user_passes_test(is_admin)
def add_user(request):
    # 🛡️ Verify JWT Token
    if not verify_jwt_session(request):
        return redirect('accounts:jwt_login')

    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        role = request.POST.get('role')

        if not username or not password:
            messages.error(request, "⚠️ Username and Password are required.")
            return redirect('accounts:add_user')

        if User.objects.filter(username=username).exists():
            messages.error(request, "⚠️ This username already exists.")
            return redirect('accounts:add_user')

        user = User.objects.create_user(username=username, email=email, password=password)
        group, _ = Group.objects.get_or_create(name=role or 'User')
        user.groups.add(group)
        UserStatus.objects.get_or_create(user=user)

        messages.success(request, f"✅ User '{username}' added successfully with role '{role}'.")
        return redirect('accounts:assign_role')

    return render(request, 'accounts/add_user.html')


# ✅ TOGGLE USER STATUS (Activate / Deactivate)
@login_required
@user_passes_test(is_admin)
def toggle_user_status(request):
    # 🛡️ Verify JWT Token
    if not verify_jwt_session(request):
        return redirect('accounts:jwt_login')

    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        status = request.POST.get('status') == 'true'

        user = get_object_or_404(User, pk=user_id)
        user_status, _ = UserStatus.objects.get_or_create(user=user)
        user_status.is_active = status
        user_status.save()

        # 🚫 Force logout if deactivated
        if not status:
            sessions = Session.objects.all()
            for s in sessions:
                data = s.get_decoded()
                if str(user.id) == str(data.get('_auth_user_id')):
                    s.delete()

        return JsonResponse({'success': True, 'status': status})

    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)
