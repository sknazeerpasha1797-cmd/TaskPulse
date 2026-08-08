from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProjectViewSet, TaskViewSet, NotificationViewSet, UserViewSet

router = DefaultRouter()
router.register(r'projects', ProjectViewSet, basename='api_project')
router.register(r'tasks', TaskViewSet, basename='api_task')
router.register(r'notifications', NotificationViewSet, basename='api_notification')
router.register(r'users', UserViewSet, basename='api_user')

urlpatterns = [
    path('', include(router.urls)),
]
