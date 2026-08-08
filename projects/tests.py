from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from projects.models import Project, ProjectMember
from tasks.models import Task
from notifications.models import Notification

User = get_user_model()

class TaskPulseTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='password123', email='test@example.com')
        self.client.login(username='testuser', password='password123')

    def test_project_creation(self):
        response = self.client.post('/projects/create/', {
            'name': 'Test Agile Project',
            'description': 'Testing Django view logic',
            'status': 'ACTIVE',
            'priority': 'HIGH'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Project.objects.filter(name='Test Agile Project').exists())

    def test_kanban_task_move(self):
        project = Project.objects.create(name='Kanban Test', owner=self.user)
        task = Task.objects.create(title='Test Task', project=project, created_by=self.user, status='TODO')
        
        response = self.client.post(f'/tasks/api/{task.id}/move/', {'status': 'IN_PROGRESS'})
        self.assertEqual(response.status_code, 200)
        
        task.refresh_from_db()
        self.assertEqual(task.status, 'IN_PROGRESS')
