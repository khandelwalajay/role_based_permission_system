from django.urls import path
from . import api_views

urlpatterns = [
    path('users/', api_views.get_users, name='api_users'),
    path('add-user/', api_views.add_user_api, name='api_add_user'),
    path('change-role/', api_views.change_role_api, name='api_change_role'),
    path('toggle-status/', api_views.toggle_status_api, name='api_toggle_status'),
]
