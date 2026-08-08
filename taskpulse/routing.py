from django.urls import re_path
from notifications import consumers as notification_consumers
from chat import consumers as chat_consumers
from tasks import consumers as kanban_consumers

websocket_urlpatterns = [
    re_path(r'ws/notifications/$', notification_consumers.NotificationConsumer.as_asgi()),
    re_path(r'ws/chat/(?P<project_id>\d+)/$', chat_consumers.ChatConsumer.as_asgi()),
    re_path(r'ws/kanban/(?P<project_id>\d+)/$', kanban_consumers.KanbanConsumer.as_asgi()),
]
