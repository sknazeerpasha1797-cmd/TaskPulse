from rest_framework import serializers
from django.contrib.auth import get_user_model
from accounts.models import Profile
from projects.models import Project, ProjectMember
from tasks.models import Task, TaskLabel, TaskChecklistItem, TaskAttachment, TaskComment
from notifications.models import Notification
from activity.models import ActivityLog

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source='full_name_or_username', read_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'full_name', 'is_blocked')

class ProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Profile
        fields = ('user', 'avatar', 'bio', 'job_title', 'phone', 'theme_preference')

class ProjectMemberSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = ProjectMember
        fields = ('id', 'user', 'role', 'joined_at')

class ProjectSerializer(serializers.ModelSerializer):
    owner = UserSerializer(read_only=True)
    completion_percentage = serializers.IntegerField(read_only=True)

    class Meta:
        model = Project
        fields = ('id', 'name', 'slug', 'description', 'status', 'priority', 'owner', 'is_archived', 'start_date', 'deadline', 'completion_percentage', 'created_at')

class TaskLabelSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskLabel
        fields = ('id', 'name', 'color')

class TaskChecklistItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskChecklistItem
        fields = ('id', 'text', 'is_completed')

class TaskCommentSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)

    class Meta:
        model = TaskComment
        fields = ('id', 'author', 'content', 'created_at')

class TaskSerializer(serializers.ModelSerializer):
    assignees = UserSerializer(many=True, read_only=True)
    labels = TaskLabelSerializer(many=True, read_only=True)
    created_by = UserSerializer(read_only=True)
    project_name = serializers.CharField(source='project.name', read_only=True)

    class Meta:
        model = Task
        fields = ('id', 'title', 'description', 'project', 'project_name', 'status', 'priority', 'due_date', 'created_by', 'assignees', 'labels', 'created_at', 'updated_at')

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ('id', 'notification_type', 'title', 'message', 'link', 'is_read', 'created_at')

class ActivityLogSerializer(serializers.ModelSerializer):
    actor = UserSerializer(read_only=True)

    class Meta:
        model = ActivityLog
        fields = ('id', 'actor', 'action_type', 'description', 'created_at')
