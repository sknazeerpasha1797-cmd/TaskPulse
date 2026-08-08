from django.urls import path
from . import views

urlpatterns = [
    path('', views.task_list_view, name='task_list'),
    path('calendar/', views.calendar_view, name='calendar_view'),
    path('kanban/<slug:slug>/', views.kanban_board_view, name='kanban_board'),
    
    # API endpoints for AJAX/Kanban interactions
    path('api/<int:task_id>/', views.task_detail_api, name='task_detail_api'),
    path('api/project/<slug:slug>/create/', views.task_create_api, name='task_create_api'),
    path('api/<int:task_id>/move/', views.task_move_api, name='task_move_api'),
    path('api/checklist/<int:item_id>/toggle/', views.task_checklist_toggle_api, name='task_checklist_toggle_api'),
    path('api/<int:task_id>/comment/', views.task_comment_add_api, name='task_comment_add_api'),
    path('api/<int:task_id>/attachment/', views.task_attachment_add_api, name='task_attachment_add_api'),
    path('api/<int:task_id>/delete/', views.task_delete_api, name='task_delete_api'),
]
