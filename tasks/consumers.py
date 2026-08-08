import json
from channels.generic.websocket import AsyncWebsocketConsumer

class KanbanConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.project_id = self.scope['url_route']['kwargs']['project_id']
        self.room_group_name = f'kanban_{self.project_id}'

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)
        action = data.get('action')

        if action == 'card_moved':
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'kanban_card_moved',
                    'task_id': data.get('task_id'),
                    'new_status': data.get('new_status'),
                    'actor_name': data.get('actor_name', 'Teammate')
                }
            )

    async def kanban_card_moved(self, event):
        await self.send(text_data=json.dumps({
            'type': 'card_moved',
            'task_id': event['task_id'],
            'new_status': event['new_status'],
            'actor_name': event['actor_name']
        }))
