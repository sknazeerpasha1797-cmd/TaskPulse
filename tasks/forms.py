from django import forms
from .models import Task, TaskComment, TaskLabel

class TaskForm(forms.ModelForm):
    due_date = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}))

    class Meta:
        model = Task
        fields = ('title', 'description', 'status', 'priority', 'due_date', 'assignees', 'labels')
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Task Title', 'class': 'form-control'}),
            'description': forms.Textarea(attrs={'placeholder': 'Detailed task description...', 'class': 'form-control', 'rows': 3}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'priority': forms.Select(attrs={'class': 'form-control'}),
            'assignees': forms.SelectMultiple(attrs={'class': 'form-control'}),
            'labels': forms.SelectMultiple(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, project=None, **kwargs):
        super().__init__(*args, **kwargs)
        if project:
            self.fields['assignees'].queryset = project.members.all() | get_user_model().objects.filter(id=project.owner.id)
            self.fields['labels'].queryset = TaskLabel.objects.filter(models.Q(project=project) | models.Q(project__isnull=True))

from django.contrib.auth import get_user_model
from django.db import models


class TaskCommentForm(forms.ModelForm):
    class Meta:
        model = TaskComment
        fields = ('content',)
        widgets = {
            'content': forms.Textarea(attrs={'placeholder': 'Add a comment... (use @username to mention)', 'class': 'form-control', 'rows': 2}),
        }
