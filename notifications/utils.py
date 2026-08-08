from .models import Notification
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

def create_notification(sender, recipient, notification_type, title, message, link=None):
    if sender == recipient:
        return None  # Don't notify self

    notification = Notification.objects.create(
        sender=sender,
        recipient=recipient,
        notification_type=notification_type,
        title=title,
        message=message,
        link=link
    )

    # Push real-time WebSocket notification if recipient is connected
    try:
        channel_layer = get_channel_layer()
        if channel_layer:
            async_to_sync(channel_layer.group_send)(
                f"user_notifications_{recipient.id}",
                {
                    'type': 'send_notification',
                    'id': notification.id,
                    'title': notification.title,
                    'message': notification.message,
                    'notification_type': notification.notification_type,
                    'link': notification.link,
                    'created_at': notification.created_at.strftime('%H:%M %b %d')
                }
            )
    except Exception as e:
        print(f"WebSocket notification broadcast error: {e}")

    return notification
