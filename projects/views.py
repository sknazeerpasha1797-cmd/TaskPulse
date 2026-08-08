import logging
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Count
from django.utils import timezone
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.urls import reverse
from .models import Project, ProjectMember, ProjectInvite
from .forms import ProjectForm, ProjectInviteForm
from tasks.models import Task
from activity.models import ActivityLog
from activity.utils import log_activity
from notifications.utils import create_notification
from django.contrib.auth import get_user_model

logger = logging.getLogger(__name__)

User = get_user_model()

@login_required
def dashboard_view(request):
    user = request.user
    
    # User accessible projects
    projects = Project.objects.filter(
        Q(owner=user) | Q(members=user)
    ).distinct()

    total_projects = projects.count()
    active_projects = projects.filter(status='ACTIVE', is_archived=False).count()
    
    # Tasks assigned to user or in user's projects
    user_tasks = Task.objects.filter(
        Q(assignees=user) | Q(project__in=projects)
    ).distinct()

    total_tasks = user_tasks.count()
    active_tasks = user_tasks.filter(status__in=['TODO', 'IN_PROGRESS', 'REVIEW']).count()
    completed_tasks = user_tasks.filter(status='COMPLETED').count()

    # Upcoming deadlines (next 7 days)
    today = timezone.now().date()
    next_week = today + timezone.timedelta(days=7)
    upcoming_tasks = user_tasks.exclude(
    status='COMPLETED'
).filter(
    due_date__gte=today,
    due_date__lte=next_week
).select_related('project').order_by('due_date')[:6]
    # Recent Team Activities
    activities = ActivityLog.objects.filter(
        Q(project__in=projects) | Q(actor=user)
    ).distinct().select_related('actor', 'project')[:10]

    # Recent Projects for quick access cards
    recent_projects = projects.filter(is_archived=False).order_by('-updated_at')[:4]

    context = {
        'total_projects': total_projects,
        'active_projects': active_projects,
        'total_tasks': total_tasks,
        'active_tasks': active_tasks,
        'completed_tasks': completed_tasks,
        'upcoming_tasks': upcoming_tasks,
        'activities': activities,
        'recent_projects': recent_projects,
    }
    return render(request, 'dashboard.html', context)


@login_required
def project_list_view(request):
    user = request.user
    query = request.GET.get('q', '')
    status_filter = request.GET.get('status', 'all')

    projects = Project.objects.filter(
        Q(owner=user) | Q(members=user)
    ).distinct()

    if query:
        projects = projects.filter(Q(name__icontains=query) | Q(description__icontains=query))

    if status_filter == 'archived':
        projects = projects.filter(is_archived=True)
    elif status_filter in ['PLANNING', 'ACTIVE', 'COMPLETED']:
        projects = projects.filter(status=status_filter, is_archived=False)
    else:
        projects = projects.filter(is_archived=False)

    return render(request, 'projects/project_list.html', {
        'projects': projects,
        'query': query,
        'status_filter': status_filter,
    })


@login_required
def project_detail_view(request, slug):
    project = get_object_or_404(Project, slug=slug)
    
    # Check permissions
    if project.owner != request.user and request.user not in project.members.all() and not request.user.is_staff:
        messages.error(request, "You do not have access to view this project.")
        return redirect('project_list')

    tasks = project.tasks.all().select_related('project').prefetch_related('assignees', 'labels')
    members = project.member_roles.select_related('user', 'user__profile')
    activities = project.activities.all().select_related('actor')[:10]

    # Task stats breakdown
    todo_count = tasks.filter(status='TODO').count()
    in_progress_count = tasks.filter(status='IN_PROGRESS').count()
    review_count = tasks.filter(status='REVIEW').count()
    completed_count = tasks.filter(status='COMPLETED').count()

    context = {
        'project': project,
        'tasks': tasks,
        'members': members,
        'activities': activities,
        'todo_count': todo_count,
        'in_progress_count': in_progress_count,
        'review_count': review_count,
        'completed_count': completed_count,
    }
    return render(request, 'projects/project_detail.html', context)


@login_required
def project_create_view(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            
            # Add owner as project member with OWNER role
            ProjectMember.objects.create(project=project, user=request.user, role='OWNER')
            
            log_activity(request.user, "CREATE_PROJECT", f"Created project '{project.name}'", project=project)
            messages.success(request, f"Project '{project.name}' created successfully!")
            return redirect('kanban_board', slug=project.slug)
    else:
        form = ProjectForm()
    return render(request, 'projects/project_form.html', {'form': form, 'title': 'Create New Project'})


@login_required
def project_edit_view(request, slug):
    project = get_object_or_404(Project, slug=slug)
    
    # Check permissions (Owner or Admin)
    member_role = ProjectMember.objects.filter(project=project, user=request.user).first()
    if project.owner != request.user and (not member_role or member_role.role not in ['OWNER', 'ADMIN']) and not request.user.is_staff:
        messages.error(request, "Permission denied: Only project owners and admins can edit settings.")
        return redirect('project_detail', slug=project.slug)

    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            log_activity(request.user, "EDIT_PROJECT", f"Updated settings for '{project.name}'", project=project)
            messages.success(request, "Project updated successfully.")
            return redirect('project_detail', slug=project.slug)
    else:
        form = ProjectForm(instance=project)
    return render(request, 'projects/project_form.html', {'form': form, 'project': project, 'title': 'Edit Project Settings'})


@login_required
def project_archive_toggle_view(request, slug):
    project = get_object_or_404(Project, slug=slug)
    if project.owner != request.user and not request.user.is_staff:
        messages.error(request, "Only the project owner can archive or unarchive projects.")
        return redirect('project_detail', slug=project.slug)

    project.is_archived = not project.is_archived
    project.save()
    status_str = "archived" if project.is_archived else "restored"
    log_activity(request.user, "ARCHIVE_PROJECT", f"{status_str.capitalize()} project '{project.name}'", project=project)
    messages.info(request, f"Project '{project.name}' has been {status_str}.")
    return redirect('project_list')


@login_required
def project_delete_view(request, slug):
    project = get_object_or_404(Project, slug=slug)
    if project.owner != request.user and not request.user.is_staff:
        messages.error(request, "Only the project owner can delete projects.")
        return redirect('project_detail', slug=project.slug)

    if request.method == 'POST':
        name = project.name
        log_activity(request.user, "DELETE_PROJECT", f"Deleted project '{name}'")
        project.delete()
        messages.success(request, f"Project '{name}' deleted permanently.")
        return redirect('project_list')
    return render(request, 'projects/project_confirm_delete.html', {'project': project})


@login_required
def project_members_view(request, slug):
    project = get_object_or_404(Project, slug=slug)
    members = project.member_roles.select_related('user', 'user__profile')
    invites = project.invites.all()

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'invite':
            invite_form = ProjectInviteForm(request.POST)
            if invite_form.is_valid():
                email = invite_form.cleaned_data['email'].lower().strip()
                role = invite_form.cleaned_data['role']
                
                # Check if recipient is already an active project member
                existing_member = ProjectMember.objects.filter(project=project, user__email__iexact=email).first()
                if existing_member:
                    messages.warning(request, f"User with email '{email}' is already an active member of this project.")
                else:
                    invite, created = ProjectInvite.objects.get_or_create(
                        project=project,
                        email=email,
                        defaults={'role': role, 'invited_by': request.user}
                    )
                    if not created:
                        invite.role = role
                        invite.invited_by = request.user
                        invite.save()

                    # Generate absolute invitation link
                    invite_url = request.build_absolute_uri(reverse('accept_invite', kwargs={'token': invite.token}))
                    
                    # Prepare email content
                    subject = f"Invitation to join project '{project.name}' on TaskPulse"
                    context = {
                        'inviter_name': request.user.full_name_or_username,
                        'project_name': project.name,
                        'role': invite.get_role_display(),
                        'invite_url': invite_url,
                    }
                    html_message = render_to_string('emails/project_invite.html', context)
                    plain_message = render_to_string('emails/project_invite.txt', context)

                    try:
                        send_mail(
                            subject=subject,
                            message=plain_message,
                            from_email=settings.DEFAULT_FROM_EMAIL,
                            recipient_list=[email],
                            html_message=html_message,
                            fail_silently=False
                        )
                        messages.success(request, f"Invitation email sent to {email}.")
                        log_activity(request.user, "INVITE_MEMBER", f"Invited {email} as {role} to project '{project.name}'", project=project)
                        
                        # Notify target user in-app if registered account exists
                        target_user = User.objects.filter(email__iexact=email).first()
                        if target_user:
                            create_notification(
                                sender=request.user,
                                recipient=target_user,
                                notification_type='PROJECT_INVITE',
                                title='Project Invitation',
                                message=f"{request.user.full_name_or_username} invited you to join project '{project.name}' as {invite.get_role_display()}.",
                                link=invite_url
                            )
                    except Exception as e:
                        err_str = str(e)
                        logger.error(f"Failed to send invitation email to {email}: {err_str}", exc_info=True)
                        if '530' in err_str or 'Authentication Required' in err_str or 'authentication failed' in err_str.lower():
                            messages.error(request, f"SMTP Authentication Required: Please configure EMAIL_HOST_USER and EMAIL_HOST_PASSWORD in your .env file. (Error: {err_str})")
                        else:
                            messages.error(request, f"Failed to send invitation email to {email}: {err_str}")

                return redirect('project_members', slug=project.slug)

        elif action == 'cancel_invite':
            invite_id = request.POST.get('invite_id')
            invite = get_object_or_404(ProjectInvite, id=invite_id, project=project)
            invite.delete()
            messages.info(request, "Invitation canceled.")
            return redirect('project_members', slug=project.slug)

        elif action == 'change_role':
            member_id = request.POST.get('member_id')
            new_role = request.POST.get('role')
            member = get_object_or_404(ProjectMember, id=member_id, project=project)
            if member.user == project.owner:
                messages.error(request, "Cannot change role of project owner.")
            else:
                member.role = new_role
                member.save()
                messages.success(request, f"Updated role for {member.user.username} to {new_role}.")
            return redirect('project_members', slug=project.slug)

        elif action == 'remove':
            member_id = request.POST.get('member_id')
            member = get_object_or_404(ProjectMember, id=member_id, project=project)
            if member.user == project.owner:
                messages.error(request, "Cannot remove project owner.")
            else:
                username = member.user.username
                member.delete()
                messages.info(request, f"Removed {username} from project.")
            return redirect('project_members', slug=project.slug)

    invite_form = ProjectInviteForm()
    return render(request, 'projects/project_members.html', {
        'project': project,
        'members': members,
        'invites': invites,
        'invite_form': invite_form
    })


def accept_invite_view(request, token):
    invite = get_object_or_404(ProjectInvite, token=token)
    project = invite.project

    if not request.user.is_authenticated:
        request.session['pending_invite_token'] = str(token)
        messages.info(request, f"Please log in or create an account to accept your invitation to project '{project.name}'.")
        return redirect(f"{reverse('login')}?next={request.path}")

    # Check if user is already a member
    existing_member = ProjectMember.objects.filter(project=project, user=request.user).first()
    if existing_member:
        invite.delete()
        messages.info(request, f"You are already an active member of project '{project.name}'.")
        return redirect('project_detail', slug=project.slug)

    if request.method == 'POST':
        # Create membership
        member = ProjectMember.objects.create(
            project=project,
            user=request.user,
            role=invite.role
        )
        
        # Notify inviter
        create_notification(
            sender=request.user,
            recipient=invite.invited_by,
            notification_type='PROJECT_INVITE',
            title='Invitation Accepted',
            message=f"{request.user.full_name_or_username} accepted your invitation to join '{project.name}'.",
            link=f"/projects/{project.slug}/members/"
        )
        
        log_activity(request.user, "JOIN_PROJECT", f"Accepted invitation and joined project '{project.name}' as {invite.role}", project=project)
        
        # Delete invitation token
        invite.delete()
        
        messages.success(request, f"Welcome to '{project.name}'! You have joined as {member.get_role_display()}.")
        return redirect('project_detail', slug=project.slug)

    return render(request, 'projects/accept_invite.html', {
        'invite': invite,
        'project': project
    })
