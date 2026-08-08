from django.urls import path
from . import views

urlpatterns = [
    path('', views.analytics_dashboard_view, name='analytics_dashboard'),
    path('api/data/', views.analytics_data_api, name='analytics_data_api'),
]
