from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from projects.models import Project, ProjectMember
from tasks.models import Task, TaskLabel, TaskChecklistItem, TaskComment
from activity.models import ActivityLog
from notifications.models import Notification

User = get_user_model()

class Command(BaseCommand):
    help = 'Populates TaskPulse database with demo users, projects, tasks, and activities'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS("Starting TaskPulse demo data seeding..."))

        # 1. Create Users
        admin_user, _ = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@taskpulse.io',
                'first_name': 'System',
                'last_name': 'Administrator',
                'is_staff': True,
                'is_superuser': True,
                'is_email_verified': True
            }
        )
        admin_user.set_password('password123')
        admin_user.save()
        if hasattr(admin_user, 'profile'):
            admin_user.profile.job_title = 'System Administrator'
            admin_user.profile.save()

        alex, _ = User.objects.get_or_create(
            username='alex_manager',
            defaults={
                'email': 'alex@taskpulse.io',
                'first_name': 'Alex',
                'last_name': 'Morgan',
                'is_email_verified': True
            }
        )
        alex.set_password('password123')
        alex.save()
        if hasattr(alex, 'profile'):
            alex.profile.job_title = 'Product Manager'
            alex.profile.save()

        sarah, _ = User.objects.get_or_create(
            username='sarah_dev',
            defaults={
                'email': 'sarah@taskpulse.io',
                'first_name': 'Sarah',
                'last_name': 'Conner',
                'is_email_verified': True
            }
        )
        sarah.set_password('password123')
        sarah.save()
        if hasattr(sarah, 'profile'):
            sarah.profile.job_title = 'Senior Backend Engineer'
            sarah.profile.save()

        mike, _ = User.objects.get_or_create(
            username='mike_designer',
            defaults={
                'email': 'mike@taskpulse.io',
                'first_name': 'Mike',
                'last_name': 'Ross',
                'is_email_verified': True
            }
        )
        mike.set_password('password123')
        mike.save()
        if hasattr(mike, 'profile'):
            mike.profile.job_title = 'Lead UI/UX Designer'
            mike.profile.save()

        self.stdout.write("Created demo users: admin, alex_manager, sarah_dev, mike_designer")

        # 2. Create Projects
        p1, _ = Project.objects.get_or_create(
            name='TaskPulse Mobile & Web App v2.0',
            defaults={
                'description': 'Cross-platform project management tool build featuring WebSockets real-time Kanban boards, Glassmorphism UI, and REST API integrations.',
                'status': 'ACTIVE',
                'priority': 'HIGH',
                'owner': alex,
                'start_date': timezone.now().date() - timedelta(days=10),
                'deadline': timezone.now().date() + timedelta(days=20)
            }
        )

        p2, _ = Project.objects.get_or_create(
            name='AWS Cloud Infrastructure Migration',
            defaults={
                'description': 'Migrating legacy monolith servers to Kubernetes clusters with automated CI/CD pipelines, Docker containerization, and PostgreSQL replication.',
                'status': 'PLANNING',
                'priority': 'MEDIUM',
                'owner': sarah,
                'start_date': timezone.now().date(),
                'deadline': timezone.now().date() + timedelta(days=45)
            }
        )

        # Assign Members
        ProjectMember.objects.get_or_create(project=p1, user=alex, defaults={'role': 'OWNER'})
        ProjectMember.objects.get_or_create(project=p1, user=sarah, defaults={'role': 'ADMIN'})
        ProjectMember.objects.get_or_create(project=p1, user=mike, defaults={'role': 'MEMBER'})

        ProjectMember.objects.get_or_create(project=p2, user=sarah, defaults={'role': 'OWNER'})
        ProjectMember.objects.get_or_create(project=p2, user=alex, defaults={'role': 'MEMBER'})

        # 3. Task Labels
        l_frontend, _ = TaskLabel.objects.get_or_create(name='Frontend', color='#3b82f6', project=p1)
        l_backend, _ = TaskLabel.objects.get_or_create(name='Backend API', color='#8b5cf6', project=p1)
        l_design, _ = TaskLabel.objects.get_or_create(name='UI/UX Design', color='#ec4899', project=p1)
        l_devops, _ = TaskLabel.objects.get_or_create(name='DevOps', color='#f59e0b', project=p2)

        # 4. Tasks for Project 1
        t1, _ = Task.objects.get_or_create(
            title='Design Glassmorphism Kanban Card UI Components',
            project=p1,
            defaults={
                'description': 'Create CSS variables and glassmorphism backdrop-blur cards for dark and light theme toggles.',
                'status': 'COMPLETED',
                'priority': 'HIGH',
                'due_date': timezone.now().date() - timedelta(days=2),
                'created_by': alex
            }
        )
        t1.assignees.add(mike)
        t1.labels.add(l_design, l_frontend)

        t2, _ = Task.objects.get_or_create(
            title='Implement Django Channels WebSockets Consumer',
            project=p1,
            defaults={
                'description': 'Set up Daphne ASGI server and notification consumers for instant task assignment push alerts.',
                'status': 'IN_PROGRESS',
                'priority': 'HIGH',
                'due_date': timezone.now().date() + timedelta(days=3),
                'created_by': alex
            }
        )
        t2.assignees.add(sarah)
        t2.labels.add(l_backend)

        t3, _ = Task.objects.get_or_create(
            title='Build Chart.js Team Workload Analytics',
            project=p1,
            defaults={
                'description': 'Expose REST API metrics endpoint returning task completion velocity and priority distribution.',
                'status': 'REVIEW',
                'priority': 'MEDIUM',
                'due_date': timezone.now().date() + timedelta(days=5),
                'created_by': sarah
            }
        )
        t3.assignees.add(alex)
        t3.labels.add(l_frontend)

        t4, _ = Task.objects.get_or_create(
            title='Integrate PostgreSQL Production Settings',
            project=p1,
            defaults={
                'description': 'Configure database environment variables with fallback to SQLite for local development.',
                'status': 'TODO',
                'priority': 'LOW',
                'due_date': timezone.now().date() + timedelta(days=12),
                'created_by': alex
            }
        )
        t4.assignees.add(sarah)
        t4.labels.add(l_backend)

        # Checklists
        TaskChecklistItem.objects.get_or_create(task=t1, text='Dark mode CSS color tokens', defaults={'is_completed': True})
        TaskChecklistItem.objects.get_or_create(task=t1, text='Drag and drop hover animations', defaults={'is_completed': True})
        TaskChecklistItem.objects.get_or_create(task=t2, text='Configure routing.py protocol switcher', defaults={'is_completed': True})
        TaskChecklistItem.objects.get_or_create(task=t2, text='Broadcast card move payloads', defaults={'is_completed': False})

        # Comments
        TaskComment.objects.get_or_create(
            task=t2,
            author=mike,
            defaults={'content': '@sarah_dev I tested the WebSockets consumer with Daphne local runner, card moves sync instantly!'}
        )

        # Activities
        ActivityLog.objects.create(actor=alex, action_type='CREATE_PROJECT', description="Created project 'TaskPulse Mobile & Web App v2.0'", project=p1)
        ActivityLog.objects.create(actor=mike, action_type='MOVE_TASK', description="Moved task 'Design Glassmorphism Kanban Card UI Components' to Completed", project=p1)

        # Notifications
        Notification.objects.create(
            sender=alex,
            recipient=sarah,
            notification_type='TASK_ASSIGNED',
            title='New Task Assigned',
            message="You were assigned to task 'Implement Django Channels WebSockets Consumer'",
            link=f"/projects/{p1.slug}/kanban/"
        )

        self.stdout.write(self.style.SUCCESS("TaskPulse demo data seeded successfully!"))
