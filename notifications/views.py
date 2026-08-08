from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Notification

@login_required
def notification_inbox_view(request):
    notifications = request.user.notifications.all().select_related('sender')
    return render(request, 'notifications/inbox.html', {'notifications': notifications})

@login_required
@require_POST
def mark_as_read_view(request, pk):
    notification = get_object_or_404(Notification, id=pk, recipient=request.user)
    notification.is_read = True
    notification.save()
    return JsonResponse({'status': 'success', 'unread_count': request.user.notifications.filter(is_read=False).count()})

@login_required
@require_POST
def mark_all_read_view(request):
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return JsonResponse({'status': 'success', 'unread_count': 0})
