from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth.models import User, Group
from .models import UserStatus
from django.shortcuts import get_object_or_404

# ✅ Get All Users
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_users(request):
    users = User.objects.all().order_by('username')
    data = []
    for u in users:
        status, _ = UserStatus.objects.get_or_create(user=u)
        data.append({
            'id': u.id,
            'username': u.username,
            'email': u.email,
            'role': u.groups.first().name if u.groups.first() else "No Role",
            'is_active': status.is_active
        })
    return Response({'users': data})


# ✅ Add User (Admin only)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_user_api(request):
    if not (request.user.is_superuser or request.user.groups.filter(name='Admin').exists()):
        return Response({'error': 'Unauthorized'}, status=403)

    username = request.data.get('username')
    email = request.data.get('email')
    password = request.data.get('password')
    role = request.data.get('role', 'User')

    if User.objects.filter(username=username).exists():
        return Response({'error': 'User already exists'}, status=400)

    user = User.objects.create_user(username=username, email=email, password=password)
    group, _ = Group.objects.get_or_create(name=role)
    user.groups.add(group)
    UserStatus.objects.get_or_create(user=user)
    return Response({'success': f'User {username} added with role {role}'})


# ✅ Change Role
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_role_api(request):
    user_id = request.data.get('user_id')
    new_role = request.data.get('role')

    user = get_object_or_404(User, pk=user_id)
    group, _ = Group.objects.get_or_create(name=new_role)
    user.groups.clear()
    user.groups.add(group)
    return Response({'success': f'Role updated to {new_role} for {user.username}'})


# ✅ Toggle User Status
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_status_api(request):
    user_id = request.data.get('user_id')
    status = request.data.get('status') == 'true'

    user = get_object_or_404(User, pk=user_id)
    user_status, _ = UserStatus.objects.get_or_create(user=user)
    user_status.is_active = status
    user_status.save()
    return Response({'success': True, 'status': status})
