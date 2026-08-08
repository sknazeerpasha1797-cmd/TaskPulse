from django import forms
from .models import Project, ProjectMember, ProjectInvite

class ProjectForm(forms.ModelForm):
    start_date = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}))
    deadline = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}))

    class Meta:
        model = Project
        fields = ('name', 'description', 'status', 'priority', 'start_date', 'deadline')
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Project Title', 'class': 'form-control'}),
            'description': forms.Textarea(attrs={'placeholder': 'Describe project goals and deliverables...', 'class': 'form-control', 'rows': 4}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'priority': forms.Select(attrs={'class': 'form-control'}),
        }


class ProjectInviteForm(forms.ModelForm):
    email = forms.EmailField(widget=forms.EmailInput(attrs={'placeholder': 'colleague@company.com', 'class': 'form-control'}))

    class Meta:
        model = ProjectInvite
        fields = ('email', 'role')
        widgets = {
            'role': forms.Select(attrs={'class': 'form-control'}),
        }
