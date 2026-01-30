from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()


class Video(models.Model):
    """Model for storing video uploads and their processing status"""
    class ProcessingStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='videos')
    video_file = models.FileField(upload_to='videos/%Y/%m/%d/', null=True, blank=True)
    thumbnail = models.ImageField(upload_to='thumbnails/%Y/%m/%d/', null=True, blank=True)
    title = models.CharField(max_length=255, blank=True, default='')  # Auto-generated if blank
    description = models.TextField(blank=True)
    duration = models.IntegerField(null=True, blank=True)  # Duration in seconds
    
    # Processing
    status = models.CharField(
        max_length=20,
        choices=ProcessingStatus.choices,
        default=ProcessingStatus.PENDING
    )
    progress = models.IntegerField(default=0)  # 0-100 percentage
    processing_started_at = models.DateTimeField(null=True, blank=True)
    processing_completed_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
    
    def save(self, *args, **kwargs):
        # Auto-generate title if not provided
        if not self.title:
            self.title = 'Golf Swing Analysis'
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.name} - {self.title}"


class SwingAnalysis(models.Model):
    """Model for storing swing analysis data"""
    class AnalysisType(models.TextChoices):
        BACKSWING = "backswing", "Backswing"
        DOWNSWING = "downswing", "Downswing"
        FOLLOW_THROUGH = "follow_through", "Follow Through"
        OVERALL = "overall", "Overall"

    video = models.OneToOneField(Video, on_delete=models.CASCADE, related_name='analysis')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='analyses')
    
    # Overall Score
    overall_score = models.FloatField(default=0)  # 0-10 scale
    
    # Swing components scores
    backswing_score = models.FloatField(default=0)
    downswing_score = models.FloatField(default=0)
    follow_through_score = models.FloatField(default=0)
    balance_score = models.FloatField(default=0)
    
    # Key insights
    key_insight = models.TextField(blank=True)
    improvement_tip = models.TextField(blank=True)
    
    # Analysis details
    detected_plane = models.CharField(max_length=100, blank=True)
    club_head_speed = models.FloatField(null=True, blank=True)  # mph
    swing_tempo = models.FloatField(null=True, blank=True)  # bpm
    
    # UI state
    is_new = models.BooleanField(default=True, help_text="Shows 'Latest Analysis Ready' banner")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Analysis for {self.video.title} - Score: {self.overall_score}"


class AnalysisImage(models.Model):
    """Model for storing analyzed frame images from videos"""
    analysis = models.ForeignKey(SwingAnalysis, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='analysis_images/%Y/%m/%d/')
    frame_number = models.IntegerField()
    timestamp = models.FloatField()  # Timestamp in video (seconds)
    annotations = models.JSONField(default=dict, blank=True)  # Stores annotation data
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['frame_number']

    def __str__(self):
        return f"Frame {self.frame_number} - {self.analysis.video.title}"


class Training(models.Model):
    """Model for training exercises"""
    class Difficulty(models.TextChoices):
        EASY = "easy", "Easy"
        MEDIUM = "medium", "Medium"
        HARD = "hard", "Hard"

    name = models.CharField(max_length=255)
    description = models.TextField()
    difficulty = models.CharField(max_length=10, choices=Difficulty.choices, default=Difficulty.EASY)
    duration = models.IntegerField()  # Duration in minutes
    icon = models.CharField(max_length=50, default="dumbbell")  # Icon identifier
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class UserTrainingPlan(models.Model):
    """Model for user's daily training plan"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='training_plan')
    training_exercises = models.ManyToManyField(Training, through='TrainingPlanExercise')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Training Plan - {self.user.name}"


class TrainingPlanExercise(models.Model):
    """Through model for training plan exercises"""
    training_plan = models.ForeignKey(UserTrainingPlan, on_delete=models.CASCADE)
    training = models.ForeignKey(Training, on_delete=models.CASCADE)
    order = models.IntegerField(default=0)
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.training_plan.user.name} - {self.training.name}"


class SkillProgress(models.Model):
    """Model for tracking user's skill progress"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='skill_progress')
    skill_name = models.CharField(max_length=255)
    progress_percentage = models.IntegerField(default=0)  # 0-100
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user', 'skill_name']

    def __str__(self):
        return f"{self.user.name} - {self.skill_name}: {self.progress_percentage}%"


class WeeklyProgress(models.Model):
    """Model for weekly progress tracking"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='weekly_progress')
    week_start = models.DateField()
    week_end = models.DateField()
    
    average_score = models.FloatField(default=0)
    total_videos_analyzed = models.IntegerField(default=0)
    improvement_percent = models.FloatField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'week_start']
        ordering = ['-week_start']

    def __str__(self):
        return f"{self.user.name} - Week {self.week_start}"


class UserPlan(models.Model):
    """Model for user subscription plan"""
    class PlanType(models.TextChoices):
        FREE = "free", "Free"
        PRO = "pro", "Pro"
        PREMIUM = "premium", "Premium"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='plan')
    plan_type = models.CharField(max_length=20, choices=PlanType.choices, default=PlanType.FREE)
    unlimited_analysis = models.BooleanField(default=False)
    priority_support = models.BooleanField(default=False)
    advanced_analytics = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.name} - {self.plan_type.upper()}"


class Notification(models.Model):
    """Model for user notifications"""
    class NotificationType(models.TextChoices):
        FEEDBACK = "feedback", "Feedback"
        TRAINING = "training", "Training"
        SYSTEM = "system", "System"
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    type = models.CharField(max_length=20, choices=NotificationType.choices)
    title = models.CharField(max_length=255)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)
    
    # Optional reference to related objects
    video = models.ForeignKey(Video, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    analysis = models.ForeignKey(SwingAnalysis, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    training = models.ForeignKey(Training, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read']),
            models.Index(fields=['user', 'type']),
        ]
    
    def __str__(self):
        return f"{self.user.name} - {self.title}"
    
    def mark_as_read(self):
        """Mark notification as read"""
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save()
