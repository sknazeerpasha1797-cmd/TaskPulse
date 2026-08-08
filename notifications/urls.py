from django.urls import path
from . import views

urlpatterns = [
    path('inbox/', views.notification_inbox_view, name='notification_inbox'),
    path('mark-read/<int:pk>/', views.mark_as_read_view, name='mark_notification_read'),
    path('mark-all-read/', views.mark_all_read_view, name='mark_all_notifications_read'),
]
