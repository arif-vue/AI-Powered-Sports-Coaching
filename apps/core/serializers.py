from rest_framework import serializers
from .models import (
    Video, SwingAnalysis, AnalysisImage, Training,
    UserTrainingPlan, TrainingPlanExercise, SkillProgress,
    WeeklyProgress, UserPlan, Notification
)
from apps.accounts.serializers import UserSerializer
from django.utils import timezone
from datetime import timedelta


class AnalysisImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnalysisImage
        fields = ['id', 'image', 'frame_number', 'timestamp', 'annotations']


class SwingAnalysisSerializer(serializers.ModelSerializer):
    images = AnalysisImageSerializer(many=True, read_only=True, source='images.all')
    video_title = serializers.CharField(source='video.title', read_only=True)
    video_thumbnail = serializers.ImageField(source='video.thumbnail', read_only=True)
    analysis_date = serializers.SerializerMethodField()

    class Meta:
        model = SwingAnalysis
        fields = [
            'id', 'video', 'video_title', 'video_thumbnail', 'overall_score', 
            'backswing_score', 'downswing_score', 'follow_through_score', 
            'balance_score', 'key_insight', 'improvement_tip', 'detected_plane', 
            'club_head_speed', 'swing_tempo', 'is_new', 'analysis_date',
            'images', 'created_at'
        ]
    
    def get_analysis_date(self, obj):
        """Format date as DD/MM/YYYY for display in banner"""
        return obj.created_at.strftime('%d/%m/%Y')


class VideoSerializer(serializers.ModelSerializer):
    analysis = SwingAnalysisSerializer(read_only=True)

    class Meta:
        model = Video
        fields = [
            'id', 'title', 'description', 'video_file', 'thumbnail',
            'duration', 'status', 'progress', 'analysis',
            'processing_started_at', 'processing_completed_at',
            'created_at', 'updated_at'
        ]
        extra_kwargs = {
            'title': {'required': False},
            'description': {'required': False},
            'thumbnail': {'required': False},
        }


class VideoUploadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Video
        fields = ['id', 'video_file', 'title', 'description']


class TrainingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Training
        fields = ['id', 'name', 'description', 'difficulty', 'duration', 'icon']


class TrainingPlanExerciseSerializer(serializers.ModelSerializer):
    training = TrainingSerializer(read_only=True)

    class Meta:
        model = TrainingPlanExercise
        fields = ['id', 'training', 'order', 'completed', 'completed_at']


class UserTrainingPlanSerializer(serializers.ModelSerializer):
    training_exercises = TrainingPlanExerciseSerializer(
        many=True,
        read_only=True,
        source='trainingplanexercise_set'
    )

    class Meta:
        model = UserTrainingPlan
        fields = ['id', 'training_exercises', 'created_at', 'updated_at']


class SkillProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = SkillProgress
        fields = ['id', 'skill_name', 'progress_percentage', 'last_updated']


class WeeklyProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = WeeklyProgress
        fields = [
            'id', 'week_start', 'week_end', 'average_score',
            'total_videos_analyzed', 'improvement_percent', 'created_at'
        ]


class UserPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserPlan
        fields = [
            'id', 'plan_type', 'unlimited_analysis',
            'priority_support', 'advanced_analytics'
        ]


class HomePageSerializer(serializers.Serializer):
    """Serializer for home page data"""
    user = UserSerializer(read_only=True)
    current_plan = UserPlanSerializer(read_only=True)
    today_training = UserTrainingPlanSerializer(read_only=True)
    latest_video = VideoSerializer(read_only=True)
    latest_analysis = SwingAnalysisSerializer(read_only=True)
    weekly_progress = WeeklyProgressSerializer(read_only=True)
    skill_progress = SkillProgressSerializer(many=True, read_only=True)


class VideoProcessingStatusSerializer(serializers.Serializer):
    """Serializer for video processing status"""
    video_id = serializers.IntegerField()
    status = serializers.CharField()
    progress = serializers.IntegerField()
    message = serializers.CharField()
    processing_started_at = serializers.DateTimeField()
    processing_completed_at = serializers.DateTimeField(required=False, allow_null=True)
    analysis = SwingAnalysisSerializer(required=False, allow_null=True)


class AnalysisResultSerializer(serializers.Serializer):
    """Serializer for analysis results"""
    analysis = SwingAnalysisSerializer(read_only=True)
    video = VideoSerializer(read_only=True)
    is_new = serializers.BooleanField()


class NotificationSerializer(serializers.ModelSerializer):
    time_ago = serializers.SerializerMethodField()
    video_title = serializers.CharField(source='video.title', read_only=True, allow_null=True)
    analysis_score = serializers.FloatField(source='analysis.overall_score', read_only=True, allow_null=True)
    training_name = serializers.CharField(source='training.name', read_only=True, allow_null=True)
    
    class Meta:
        model = Notification
        fields = [
            'id', 'type', 'title', 'message', 'is_read', 
            'created_at', 'read_at', 'time_ago', 'video', 'analysis', 
            'training', 'video_title', 'analysis_score', 'training_name'
        ]
        read_only_fields = ['created_at', 'read_at']
    
    def get_time_ago(self, obj):
        """Format time ago in a human-readable format"""
        now = timezone.now()
        diff = now - obj.created_at
        
        if diff < timedelta(minutes=1):
            return "Just now"
        elif diff < timedelta(hours=1):
            minutes = int(diff.total_seconds() / 60)
            return f"{minutes}m ago"
        elif diff < timedelta(days=1):
            hours = int(diff.total_seconds() / 3600)
            return f"{hours}h ago"
        elif diff < timedelta(days=30):
            days = diff.days
            return f"{days}d ago"
        elif diff < timedelta(days=365):
            months = diff.days // 30
            return f"{months}mo ago"
        else:
            years = diff.days // 365
            return f"{years}y ago"
