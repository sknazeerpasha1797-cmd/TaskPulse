from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta
from projects.models import Project
from tasks.models import Task
from django.contrib.auth import get_user_model

User = get_user_model()

@login_required
def analytics_dashboard_view(request):
    user = request.user
    user_projects = Project.objects.filter(Q(owner=user) | Q(members=user)).distinct()
    tasks = Task.objects.filter(project__in=user_projects)

    total_projects = user_projects.count()
    total_tasks = tasks.count()
    completed_tasks = tasks.filter(status='COMPLETED').count()

    completion_rate = int((completed_tasks / total_tasks * 100)) if total_tasks > 0 else 0

    context = {
        'total_projects': total_projects,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'completion_rate': completion_rate,
        'user_projects': user_projects,
    }
    return render(request, 'analytics/dashboard.html', context)


@login_required
def analytics_data_api(request):
    user = request.user
    project_id = request.GET.get('project_id')

    user_projects = Project.objects.filter(Q(owner=user) | Q(members=user)).distinct()
    
    if project_id and project_id != 'all':
        tasks = Task.objects.filter(project__id=project_id, project__in=user_projects)
    else:
        tasks = Task.objects.filter(project__in=user_projects)

    # 1. Status Breakdown
    status_data = {
        'TODO': tasks.filter(status='TODO').count(),
        'IN_PROGRESS': tasks.filter(status='IN_PROGRESS').count(),
        'REVIEW': tasks.filter(status='REVIEW').count(),
        'COMPLETED': tasks.filter(status='COMPLETED').count(),
    }

    # 2. Priority Breakdown
    priority_data = {
        'LOW': tasks.filter(priority='LOW').count(),
        'MEDIUM': tasks.filter(priority='MEDIUM').count(),
        'HIGH': tasks.filter(priority='HIGH').count(),
    }

    # 3. Team Performance (Top assignees task counts)
    team_members = User.objects.filter(assigned_tasks__in=tasks).annotate(
        completed_count=Count('assigned_tasks', filter=Q(assigned_tasks__status='COMPLETED', assigned_tasks__in=tasks)),
        active_count=Count('assigned_tasks', filter=Q(assigned_tasks__status__in=['TODO', 'IN_PROGRESS', 'REVIEW'], assigned_tasks__in=tasks))
    ).distinct()[:8]

    team_labels = [u.full_name_or_username for u in team_members]
    team_completed = [u.completed_count for u in team_members]
    team_active = [u.active_count for u in team_members]

    # 4. Weekly Productivity Trend (Last 7 days)
    today = timezone.now().date()
    days_labels = []
    created_counts = []
    completed_counts = []

    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        days_labels.append(day.strftime('%b %d'))
        created_counts.append(tasks.filter(created_at__date=day).count())
        completed_counts.append(tasks.filter(status='COMPLETED', updated_at__date=day).count())

    data = {
        'status': status_data,
        'priority': priority_data,
        'team': {
            'labels': team_labels,
            'completed': team_completed,
            'active': team_active,
        },
        'trend': {
            'labels': days_labels,
            'created': created_counts,
            'completed': completed_counts,
        }
    }
    return JsonResponse(data)
