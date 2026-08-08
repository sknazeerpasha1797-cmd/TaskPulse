from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('password-reset/', views.password_reset_view, name='password_reset'),
    path('toggle-theme/', views.toggle_theme_view, name='toggle_theme'),
    path('admin-panel/', views.admin_users_list_view, name='admin_panel'),
    path('admin-panel/toggle-block/<int:user_id>/', views.toggle_user_block_view, name='toggle_user_block'),
]
