from django.urls import path
from . import views

urlpatterns = [
    path('', views.project_list_view, name='project_list'),
    path('create/', views.project_create_view, name='project_create'),
    path('invites/<uuid:token>/', views.accept_invite_view, name='accept_invite'),
    path('<slug:slug>/', views.project_detail_view, name='project_detail'),
    path('<slug:slug>/edit/', views.project_edit_view, name='project_edit'),
    path('<slug:slug>/archive/', views.project_archive_toggle_view, name='project_archive_toggle'),
    path('<slug:slug>/delete/', views.project_delete_view, name='project_delete'),
    path('<slug:slug>/members/', views.project_members_view, name='project_members'),
]
