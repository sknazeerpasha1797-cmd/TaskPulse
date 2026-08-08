from django.urls import path
from . import views

urlpatterns = [
    path('project/<slug:slug>/', views.project_chat_view, name='project_chat'),
]
