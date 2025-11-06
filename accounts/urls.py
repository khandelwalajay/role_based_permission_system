from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('signup/', views.signup, name='signup'),
    path('assign-role/', views.assign_role, name='assign_role'),
    path('add-user/', views.add_user, name='add_user'),
    path('toggle-user-status/', views.toggle_user_status, name='toggle_user_status'),  # ✅ Fixed
    
    path('jwt-login/', views.jwt_login, name='jwt_login'),
    path('jwt-logout/', views.jwt_logout, name='jwt_logout'),
    path('assign-role/', views.assign_role, name='assign_role'),
]
