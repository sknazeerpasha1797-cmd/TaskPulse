from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from projects.models import Project
from .models import ChatMessage

@login_required
def project_chat_view(request, slug):
    project = get_object_or_404(Project, slug=slug)
    
    # Check access
    if project.owner != request.user and request.user not in project.members.all() and not request.user.is_staff:
        return redirect('project_list')

    recent_messages = project.chat_messages.select_related('sender', 'sender__profile')[:50]

    return render(request, 'chat/project_chat.html', {
        'project': project,
        'recent_messages': recent_messages
    })
