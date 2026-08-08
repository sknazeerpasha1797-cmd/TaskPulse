import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from projects.models import Project
from .models import ChatMessage

User = get_user_model()

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.project_id = self.scope['url_route']['kwargs']['project_id']
        self.room_group_name = f'chat_project_{self.project_id}'
        self.user = self.scope['user']

        if not self.user.is_authenticated:
            await self.close()
            return

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )

    async def receive(self, text_data):
        data = json.loads(text_data)
        message_text = data.get('message', '').strip()

        if message_text:
            msg_obj = await self.save_message(self.user, self.project_id, message_text)
            
            avatar_url = '/static/images/default-avatar.png'
            if hasattr(self.user, 'profile') and self.user.profile.avatar:
                avatar_url = self.user.profile.avatar.url

            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    'id': msg_obj.id,
                    'message': msg_obj.message,
                    'sender_id': self.user.id,
                    'sender_username': self.user.username,
                    'sender_name': self.user.full_name_or_username,
                    'sender_avatar': avatar_url,
                    'timestamp': msg_obj.timestamp.strftime('%H:%M %b %d')
                }
            )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps(event))

    @database_sync_to_async
    def save_message(self, user, project_id, message_text):
        project = Project.objects.get(id=project_id)
        return ChatMessage.objects.create(
            project=project,
            sender=user,
            message=message_text
        )
