from django.contrib import admin
from .models import ChatMessage

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('project', 'sender', 'message', 'timestamp')
    list_filter = ('project', 'timestamp')
    search_fields = ('message', 'sender__username', 'project__name')
