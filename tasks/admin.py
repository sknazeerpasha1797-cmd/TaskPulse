from django.contrib import admin
from .models import Task, TaskLabel, TaskChecklistItem, TaskAttachment, TaskComment

class TaskChecklistItemInline(admin.TabularInline):
    model = TaskChecklistItem
    extra = 1

class TaskAttachmentInline(admin.TabularInline):
    model = TaskAttachment
    extra = 0

class TaskCommentInline(admin.StackedInline):
    model = TaskComment
    extra = 0

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'project', 'status', 'priority', 'due_date', 'created_by', 'created_at')
    list_filter = ('status', 'priority', 'project', 'due_date')
    search_fields = ('title', 'description', 'project__name')
    inlines = [TaskChecklistItemInline, TaskAttachmentInline, TaskCommentInline]

@admin.register(TaskLabel)
class TaskLabelAdmin(admin.ModelAdmin):
    list_display = ('name', 'color', 'project')
    search_fields = ('name',)

@admin.register(TaskComment)
class TaskCommentAdmin(admin.ModelAdmin):
    list_display = ('task', 'author', 'created_at')
    search_fields = ('content', 'author__username', 'task__title')
