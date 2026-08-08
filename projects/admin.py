from django.contrib import admin
from .models import Project, ProjectMember, ProjectInvite

class ProjectMemberInline(admin.TabularInline):
    model = ProjectMember
    extra = 1

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'status', 'priority', 'owner', 'is_archived', 'deadline', 'created_at')
    list_filter = ('status', 'priority', 'is_archived', 'created_at')
    search_fields = ('name', 'description', 'owner__username')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProjectMemberInline]

@admin.register(ProjectMember)
class ProjectMemberAdmin(admin.ModelAdmin):
    list_display = ('project', 'user', 'role', 'joined_at')
    list_filter = ('role', 'joined_at')
    search_fields = ('project__name', 'user__username', 'user__email')

@admin.register(ProjectInvite)
class ProjectInviteAdmin(admin.ModelAdmin):
    list_display = ('project', 'email', 'role', 'invited_by', 'created_at')
