import json
import re
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseForbidden
from django.views.decorators.http import require_POST
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth import get_user_model

from .models import Task, TaskLabel, TaskChecklistItem, TaskAttachment, TaskComment
from .forms import TaskForm, TaskCommentForm
from projects.models import Project
from activity.utils import log_activity
from notifications.utils import create_notification

User = get_user_model()

@login_required
def kanban_board_view(request, slug):
    project = get_object_or_404(Project, slug=slug)
    
    # Check permissions
    if project.owner != request.user and request.user not in project.members.all() and not request.user.is_staff:
        messages.error(request, "Access denied to project Kanban board.")
        return redirect('project_list')

    tasks = project.tasks.all().prefetch_related('assignees', 'labels', 'checklist_items', 'comments', 'attachments')

    # Columns breakdown
    todo_tasks = tasks.filter(status='TODO')
    in_progress_tasks = tasks.filter(status='IN_PROGRESS')
    review_tasks = tasks.filter(status='REVIEW')
    completed_tasks = tasks.filter(status='COMPLETED')

    project_members = project.members.all() | User.objects.filter(id=project.owner.id)

    return render(request, 'tasks/kanban_board.html', {
        'project': project,
        'todo_tasks': todo_tasks,
        'in_progress_tasks': in_progress_tasks,
        'review_tasks': review_tasks,
        'completed_tasks': completed_tasks,
        'project_members': project_members.distinct(),
    })


@login_required
def task_detail_api(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    
    # Verify access
    if task.project.owner != request.user and request.user not in task.project.members.all() and not request.user.is_staff:
        return JsonResponse({'error': 'Unauthorized'}, status=403)

    checklist_items = list(task.checklist_items.values('id', 'text', 'is_completed'))
    attachments = [{
        'id': a.id,
        'name': a.file_name,
        'url': a.file.url,
        'uploaded_by': a.uploaded_by.username,
        'uploaded_at': a.uploaded_at.strftime('%Y-%m-%d %H:%M')
    } for a in task.attachments.select_related('uploaded_by')]

    comments = [{
        'id': c.id,
        'author_username': c.author.username,
        'author_avatar': c.author.profile.avatar.url if c.author.profile.avatar else '/static/images/default-avatar.png',
        'content': c.content,
        'created_at': c.created_at.strftime('%b %d, %Y %H:%M')
    } for c in task.comments.select_related('author', 'author__profile')]

    assignees = [{'id': u.id, 'username': u.username, 'full_name': u.full_name_or_username} for u in task.assignees.all()]
    labels = [{'id': l.id, 'name': l.name, 'color': l.color} for l in task.labels.all()]

    data = {
        'id': task.id,
        'title': task.title,
        'description': task.description or '',
        'status': task.status,
        'priority': task.priority,
        'due_date': task.due_date.strftime('%Y-%m-%d') if task.due_date else '',
        'project_name': task.project.name,
        'created_by': task.created_by.username,
        'assignees': assignees,
        'labels': labels,
        'checklist_items': checklist_items,
        'attachments': attachments,
        'comments': comments
    }
    return JsonResponse(data)


@login_required
@require_POST
def task_create_api(request, slug):
    project = get_object_or_404(Project, slug=slug)
    title = request.POST.get('title')
    status = request.POST.get('status', 'TODO')
    priority = request.POST.get('priority', 'MEDIUM')
    due_date = request.POST.get('due_date') or None

    if not title:
        return JsonResponse({'status': 'error', 'message': 'Title is required'}, status=400)

    task = Task.objects.create(
        title=title,
        project=project,
        status=status,
        priority=priority,
        due_date=due_date,
        created_by=request.user
    )

    assignee_ids = request.POST.getlist('assignees')
    if assignee_ids:
        task.assignees.set(assignee_ids)
        # Notify assignees
        for user_id in assignee_ids:
            if int(user_id) != request.user.id:
                assignee = User.objects.filter(id=user_id).first()
                if assignee:
                    create_notification(
                        sender=request.user,
                        recipient=assignee,
                        notification_type='TASK_ASSIGNED',
                        title='New Task Assigned',
                        message=f"You were assigned to task '{task.title}' in {project.name}.",
                        link=f"/projects/{project.slug}/kanban/"
                    )

    log_activity(request.user, "CREATE_TASK", f"Created task '{task.title}'", project=project)

    return JsonResponse({
        'status': 'success',
        'task': {
            'id': task.id,
            'title': task.title,
            'status': task.status,
            'priority': task.priority,
            'due_date': task.due_date.strftime('%b %d') if task.due_date else ''
        }
    })


@login_required
@require_POST
def task_move_api(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    new_status = request.POST.get('status')
    
    if new_status not in ['TODO', 'IN_PROGRESS', 'REVIEW', 'COMPLETED']:
        return JsonResponse({'status': 'error', 'message': 'Invalid status'}, status=400)

    old_status = task.status
    task.status = new_status
    task.save()

    log_activity(request.user, "MOVE_TASK", f"Moved task '{task.title}' from {old_status} to {new_status}", project=task.project)

    # Trigger notification if task completed
    if new_status == 'COMPLETED' and old_status != 'COMPLETED':
        if task.created_by != request.user:
            create_notification(
                sender=request.user,
                recipient=task.created_by,
                notification_type='TASK_COMPLETED',
                title='Task Completed',
                message=f"Task '{task.title}' was marked completed by {request.user.full_name_or_username}.",
                link=f"/projects/{task.project.slug}/kanban/"
            )

    return JsonResponse({'status': 'success', 'task_id': task.id, 'new_status': new_status})


@login_required
@require_POST
def task_checklist_toggle_api(request, item_id):
    item = get_object_or_404(TaskChecklistItem, id=item_id)
    item.is_completed = not item.is_completed
    item.save()
    progress = item.task.checklist_progress
    return JsonResponse({'status': 'success', 'is_completed': item.is_completed, 'progress': progress})


@login_required
@require_POST
def task_comment_add_api(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    content = request.POST.get('content', '').strip()
    if not content:
        return JsonResponse({'status': 'error', 'message': 'Comment cannot be empty'}, status=400)

    comment = TaskComment.objects.create(task=task, author=request.user, content=content)
    
    # Check for @mentions (e.g., @john_doe)
    mentions = re.findall(r'@(\w+)', content)
    for username in set(mentions):
        mentioned_user = User.objects.filter(username=username).first()
        if mentioned_user and mentioned_user != request.user:
            create_notification(
                sender=request.user,
                recipient=mentioned_user,
                notification_type='MENTION',
                title='Mentioned in Comment',
                message=f"{request.user.full_name_or_username} mentioned you in a comment on '{task.title}'.",
                link=f"/projects/{task.project.slug}/kanban/"
            )

    # Notify assignees
    for assignee in task.assignees.exclude(id=request.user.id):
        create_notification(
            sender=request.user,
            recipient=assignee,
            notification_type='COMMENT',
            title='New Comment on Task',
            message=f"{request.user.full_name_or_username} commented on '{task.title}'.",
            link=f"/projects/{task.project.slug}/kanban/"
        )

    log_activity(request.user, "COMMENT", f"Commented on task '{task.title}'", project=task.project)

    return JsonResponse({
        'status': 'success',
        'comment': {
            'id': comment.id,
            'author': comment.author.username,
            'content': comment.content,
            'created_at': comment.created_at.strftime('%b %d, %Y %H:%M')
        }
    })


@login_required
@require_POST
def task_attachment_add_api(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    uploaded_file = request.FILES.get('file')

    if not uploaded_file:
        return JsonResponse({'status': 'error', 'message': 'No file selected'}, status=400)

    attachment = TaskAttachment.objects.create(
        task=task,
        file=uploaded_file,
        file_name=uploaded_file.name,
        file_size=uploaded_file.size,
        uploaded_by=request.user
    )

    log_activity(request.user, "ATTACHMENT", f"Attached file '{attachment.file_name}' to task '{task.title}'", project=task.project)

    return JsonResponse({
        'status': 'success',
        'attachment': {
            'id': attachment.id,
            'name': attachment.file_name,
            'url': attachment.file.url,
            'uploaded_by': attachment.uploaded_by.username,
            'uploaded_at': attachment.uploaded_at.strftime('%Y-%m-%d %H:%M')
        }
    })


@login_required
@require_POST
def task_delete_api(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    title = task.title
    project = task.project
    
    if task.created_by != request.user and project.owner != request.user and not request.user.is_staff:
        return JsonResponse({'status': 'error', 'message': 'Permission denied'}, status=403)

    log_activity(request.user, "DELETE_TASK", f"Deleted task '{title}'", project=project)
    task.delete()
    return JsonResponse({'status': 'success', 'task_id': task_id})


@login_required
def task_list_view(request):
    user = request.user
    query = request.GET.get('q', '')
    priority_filter = request.GET.get('priority', '')
    project_filter = request.GET.get('project', '')
    status_filter = request.GET.get('status', '')

    user_projects = Project.objects.filter(Q(owner=user) | Q(members=user)).distinct()
    tasks = Task.objects.filter(project__in=user_projects).select_related('project', 'created_by').prefetch_related('assignees', 'labels')

    if query:
        tasks = tasks.filter(Q(title__icontains=query) | Q(description__icontains=query))

    if priority_filter:
        tasks = tasks.filter(priority=priority_filter)

    if project_filter:
        tasks = tasks.filter(project__id=project_filter)

    if status_filter:
        tasks = tasks.filter(status=status_filter)

    return render(request, 'tasks/task_list.html', {
        'tasks': tasks,
        'user_projects': user_projects,
        'query': query,
        'priority_filter': priority_filter,
        'project_filter': project_filter,
        'status_filter': status_filter,
    })


@login_required
def calendar_view(request):
    user = request.user
    user_projects = Project.objects.filter(Q(owner=user) | Q(members=user)).distinct()
    tasks = Task.objects.filter(project__in=user_projects, due_date__isnull=False).select_related('project')

    events = [{
        'id': t.id,
        'title': t.title,
        'start': t.due_date.strftime('%Y-%m-%d'),
        'project': t.project.name,
        'status': t.status,
        'priority': t.priority,
        'link': f"/projects/{t.project.slug}/kanban/"
    } for t in tasks]

    return render(request, 'tasks/calendar_view.html', {'events_json': json.dumps(events)})
