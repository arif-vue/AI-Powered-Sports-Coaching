from django.contrib import admin
from .models import (
    Video, SwingAnalysis, AnalysisImage, Training,
    UserTrainingPlan, TrainingPlanExercise, SkillProgress,
    WeeklyProgress, UserPlan, Notification
)


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'title', 'status', 'progress', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['title', 'user__email', 'user__name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(SwingAnalysis)
class SwingAnalysisAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'video', 'overall_score', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__email', 'user__name', 'video__title']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(AnalysisImage)
class AnalysisImageAdmin(admin.ModelAdmin):
    list_display = ['id', 'analysis', 'frame_number', 'timestamp']
    list_filter = ['created_at']
    search_fields = ['analysis__video__title']


@admin.register(Training)
class TrainingAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'difficulty', 'duration']
    list_filter = ['difficulty']
    search_fields = ['name', 'description']


@admin.register(UserTrainingPlan)
class UserTrainingPlanAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'created_at']
    search_fields = ['user__email', 'user__name']


@admin.register(TrainingPlanExercise)
class TrainingPlanExerciseAdmin(admin.ModelAdmin):
    list_display = ['id', 'training_plan', 'training', 'order', 'completed']
    list_filter = ['completed']
    search_fields = ['training_plan__user__email', 'training__name']


@admin.register(SkillProgress)
class SkillProgressAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'skill_name', 'progress_percentage', 'last_updated']
    list_filter = ['last_updated']
    search_fields = ['user__email', 'user__name', 'skill_name']


@admin.register(WeeklyProgress)
class WeeklyProgressAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'week_start', 'week_end', 'average_score', 'improvement_percent']
    list_filter = ['week_start']
    search_fields = ['user__email', 'user__name']


@admin.register(UserPlan)
class UserPlanAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'plan_type', 'created_at']
    list_filter = ['plan_type']
    search_fields = ['user__email', 'user__name']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'type', 'title', 'is_read', 'created_at']
    list_filter = ['type', 'is_read', 'created_at']
    search_fields = ['user__name', 'user__email', 'title', 'message']
    readonly_fields = ['created_at', 'read_at']
    list_per_page = 50
    
    fieldsets = (
        ('User & Type', {
            'fields': ('user', 'type')
        }),
        ('Content', {
            'fields': ('title', 'message')
        }),
        ('Status', {
            'fields': ('is_read', 'read_at')
        }),
        ('References', {
            'fields': ('video', 'analysis', 'training'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at',)
        }),
    )
    
    actions = ['mark_as_read', 'mark_as_unread']
    
    def mark_as_read(self, request, queryset):
        from django.utils import timezone
        updated = queryset.update(is_read=True, read_at=timezone.now())
        self.message_user(request, f'{updated} notifications marked as read.')
    mark_as_read.short_description = 'Mark selected as read'
    
    def mark_as_unread(self, request, queryset):
        updated = queryset.update(is_read=False, read_at=None)
        self.message_user(request, f'{updated} notifications marked as unread.')
    mark_as_unread.short_description = 'Mark selected as unread'
