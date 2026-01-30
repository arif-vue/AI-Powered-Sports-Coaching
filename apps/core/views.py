from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.utils import timezone
from datetime import timedelta
from django.db.models import Q, Avg

from .models import (
    Video, SwingAnalysis, AnalysisImage, Training,
    UserTrainingPlan, TrainingPlanExercise, SkillProgress,
    WeeklyProgress, UserPlan, Notification
)
from .serializers import (
    VideoSerializer, SwingAnalysisSerializer, AnalysisImageSerializer,
    TrainingSerializer, UserTrainingPlanSerializer, SkillProgressSerializer,
    WeeklyProgressSerializer, UserPlanSerializer, HomePageSerializer,
    VideoProcessingStatusSerializer, VideoUploadSerializer, AnalysisResultSerializer,
    NotificationSerializer
)


class HomePageViewSet(viewsets.ViewSet):
    """
    API endpoint for home page - aggregates all user data
    """
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['get'])
    def get_home_data(self, request):
        """Get all home page data for the authenticated user"""
        user = request.user

        # Get user plan
        try:
            user_plan = user.plan
        except UserPlan.DoesNotExist:
            user_plan = UserPlan.objects.create(user=user, plan_type=UserPlan.PlanType.FREE)

        # Get training plan
        try:
            training_plan = user.training_plan
        except UserTrainingPlan.DoesNotExist:
            training_plan = None

        # Check if user has any videos
        has_videos = user.videos.exists()

        # Get latest NEW analysis for "Latest Analysis Ready" banner
        latest_new_analysis = user.analyses.filter(is_new=True).first()

        # Get latest completed video
        latest_video = user.videos.filter(status=Video.ProcessingStatus.COMPLETED).first()

        # Get latest analysis (for display)
        latest_analysis = user.analyses.first()

        # Get last video (different from latest for "View Last Video" section)
        last_video = None
        if latest_analysis:
            last_video = user.videos.filter(
                status=Video.ProcessingStatus.COMPLETED
            ).exclude(id=latest_analysis.video.id).first()

        # Get this week's progress
        today = timezone.now().date()
        week_start = today - timedelta(days=today.weekday())
        weekly_progress = user.weekly_progress.filter(
            week_start=week_start
        ).first()

        # Get skill progress
        skill_progress = user.skill_progress.all()

        # Import serializers here to avoid circular import
        from apps.accounts.serializers import UserSerializer

        data = {
            'user': UserSerializer(user, context={'request': request}).data,
            'has_videos': has_videos,
            'latest_analysis_ready': {
                'show_banner': latest_new_analysis is not None,
                'analysis': SwingAnalysisSerializer(latest_new_analysis).data if latest_new_analysis else None,
            },
            'current_plan': UserPlanSerializer(user_plan).data if user_plan else None,
            'today_training': UserTrainingPlanSerializer(training_plan).data if training_plan else None,
            'latest_video': VideoSerializer(latest_video).data if latest_video else None,
            'latest_analysis': SwingAnalysisSerializer(latest_analysis).data if latest_analysis else None,
            'last_video': VideoSerializer(last_video).data if last_video else None,
            'weekly_progress': WeeklyProgressSerializer(weekly_progress).data if weekly_progress else None,
            'skill_progress': SkillProgressSerializer(skill_progress, many=True).data
        }

        return Response(data)


class VideoViewSet(viewsets.ModelViewSet):
    """
    API endpoints for video uploads and management
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = VideoSerializer
    parser_classes = (MultiPartParser, FormParser)

    def get_queryset(self):
        # Handle swagger schema generation
        if getattr(self, 'swagger_fake_view', False):
            return Video.objects.none()
        return Video.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['get'])
    def processing_status(self, request, pk=None):
        """Get video processing status"""
        video = self.get_object()

        # Simulate processing progress
        if video.status == Video.ProcessingStatus.PENDING:
            video.status = Video.ProcessingStatus.PROCESSING
            video.progress = 0
            video.processing_started_at = timezone.now()
            video.save()

        # Get analysis if completed
        analysis = None
        if video.status == Video.ProcessingStatus.COMPLETED:
            try:
                analysis = video.analysis
            except SwingAnalysis.DoesNotExist:
                pass

        data = {
            'video_id': video.id,
            'status': video.status,
            'progress': video.progress,
            'message': f'Video {video.status.replace("_", " ").title()}',
            'processing_started_at': video.processing_started_at,
            'processing_completed_at': video.processing_completed_at,
            'analysis': analysis
        }

        serializer = VideoProcessingStatusSerializer(data)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def complete_processing(self, request, pk=None):
        """Mark video as completed and create analysis"""
        video = self.get_object()
        video.status = Video.ProcessingStatus.COMPLETED
        video.progress = 100
        video.processing_completed_at = timezone.now()
        video.save()

        # Create analysis if not exists
        if not hasattr(video, 'analysis'):
            analysis = SwingAnalysis.objects.create(
                video=video,
                user=video.user,
                overall_score=7.5,
                backswing_score=7.8,
                downswing_score=7.2,
                follow_through_score=7.5,
                balance_score=7.6,
                key_insight="Your backswing plane has improved by 15' since last week. Keep your left arm stronger even better results.",
                improvement_tip="Focus on maintaining consistent tempo throughout your swing.",
                detected_plane="-2.5°",
                club_head_speed=88.5,
                swing_tempo=85.0
            )

            # Create dummy analysis images
            for i in range(3):
                AnalysisImage.objects.create(
                    analysis=analysis,
                    image=None,
                    frame_number=i,
                    timestamp=float(i) * 0.5,
                    annotations={
                        'joints': ['shoulder', 'elbow', 'wrist', 'hip', 'knee'],
                        'plane': '-2.5°',
                        'confidence': 0.95 - (i * 0.05)
                    }
                )

        serializer = VideoSerializer(video)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def upload_video(self, request):
        """Upload a new video"""
        serializer = VideoUploadSerializer(data=request.data)
        if serializer.is_valid():
            video = serializer.save(user=request.user)
            return Response(
                VideoSerializer(video).data,
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class SwingAnalysisViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoints for swing analysis results
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = SwingAnalysisSerializer

    def get_queryset(self):
        # Handle swagger schema generation
        if getattr(self, 'swagger_fake_view', False):
            return SwingAnalysis.objects.none()
        return SwingAnalysis.objects.filter(user=self.request.user)

    @action(detail=False, methods=['get'])
    def latest(self, request):
        """Get latest analysis"""
        analysis = self.get_queryset().first()
        if analysis:
            serializer = self.get_serializer(analysis)
            return Response(serializer.data)
        return Response({}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['get'])
    def this_week(self, request):
        """Get analyses from this week"""
        today = timezone.now().date()
        week_start = today - timedelta(days=today.weekday())
        
        analyses = self.get_queryset().filter(created_at__date__gte=week_start)
        serializer = self.get_serializer(analyses, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def mark_viewed(self, request, pk=None):
        """Mark analysis as viewed (dismiss 'Latest Analysis Ready' banner)"""
        analysis = self.get_object()
        analysis.is_new = False
        analysis.save()
        return Response({
            'message': 'Analysis marked as viewed',
            'is_new': False
        })
        serializer = self.get_serializer(analyses, many=True)
        return Response(serializer.data)


class AnalysisImageViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoints for analysis images
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = AnalysisImageSerializer

    def get_queryset(self):
        analysis_id = self.request.query_params.get('analysis_id')
        if analysis_id:
            return AnalysisImage.objects.filter(analysis_id=analysis_id)
        return AnalysisImage.objects.none()


class TrainingViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoints for training exercises
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = TrainingSerializer
    queryset = Training.objects.all()

    @action(detail=False, methods=['get'])
    def by_difficulty(self, request):
        """Get trainings filtered by difficulty"""
        difficulty = request.query_params.get('difficulty')
        if difficulty:
            trainings = Training.objects.filter(difficulty=difficulty)
            serializer = self.get_serializer(trainings, many=True)
            return Response(serializer.data)
        return Response(self.get_serializer(Training.objects.all(), many=True).data)


class UserTrainingPlanViewSet(viewsets.ModelViewSet):
    """
    API endpoints for user training plans
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserTrainingPlanSerializer

    def get_queryset(self):
        # Handle swagger schema generation
        if getattr(self, 'swagger_fake_view', False):
            return UserTrainingPlan.objects.none()
        return UserTrainingPlan.objects.filter(user=self.request.user)

    def get_object(self):
        try:
            return self.request.user.training_plan
        except UserTrainingPlan.DoesNotExist:
            return None

    @action(detail=False, methods=['get'])
    def my_plan(self, request):
        """Get current user's training plan"""
        plan = self.get_object()
        if plan:
            serializer = self.get_serializer(plan)
            return Response(serializer.data)
        return Response({}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['post'])
    def create_or_update(self, request):
        """Create or update training plan"""
        plan, created = UserTrainingPlan.objects.get_or_create(user=request.user)
        
        # Add trainings if provided
        training_ids = request.data.get('training_ids', [])
        if training_ids:
            plan.training_exercises.clear()
            for idx, training_id in enumerate(training_ids):
                training = Training.objects.get(id=training_id)
                TrainingPlanExercise.objects.create(
                    training_plan=plan,
                    training=training,
                    order=idx
                )
        
        serializer = self.get_serializer(plan)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def complete_exercise(self, request):
        """Mark training exercise as completed"""
        exercise_id = request.data.get('exercise_id')
        try:
            exercise = TrainingPlanExercise.objects.get(id=exercise_id)
            exercise.completed = True
            exercise.completed_at = timezone.now()
            exercise.save()
            return Response({'status': 'Exercise marked as completed'})
        except TrainingPlanExercise.DoesNotExist:
            return Response(
                {'error': 'Exercise not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class SkillProgressViewSet(viewsets.ModelViewSet):
    """
    API endpoints for skill progress tracking
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = SkillProgressSerializer

    def get_queryset(self):
        # Handle swagger schema generation
        if getattr(self, 'swagger_fake_view', False):
            return SkillProgress.objects.none()
        return SkillProgress.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get'])
    def my_skills(self, request):
        """Get all skills for current user"""
        skills = self.get_queryset()
        serializer = self.get_serializer(skills, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def update_progress(self, request):
        """Update skill progress"""
        skill_name = request.data.get('skill_name')
        progress = request.data.get('progress_percentage')
        
        skill, created = SkillProgress.objects.get_or_create(
            user=request.user,
            skill_name=skill_name
        )
        skill.progress_percentage = progress
        skill.save()
        
        serializer = self.get_serializer(skill)
        return Response(serializer.data)


class WeeklyProgressViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoints for weekly progress
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = WeeklyProgressSerializer

    def get_queryset(self):
        # Handle swagger schema generation
        if getattr(self, 'swagger_fake_view', False):
            return WeeklyProgress.objects.none()
        return WeeklyProgress.objects.filter(user=self.request.user)

    @action(detail=False, methods=['get'])
    def this_week(self, request):
        """Get this week's progress"""
        today = timezone.now().date()
        week_start = today - timedelta(days=today.weekday())
        
        progress = self.get_queryset().filter(week_start=week_start).first()
        if progress:
            serializer = self.get_serializer(progress)
            return Response(serializer.data)
        return Response({}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['get'])
    def last_4_weeks(self, request):
        """Get last 4 weeks of progress"""
        today = timezone.now().date()
        four_weeks_ago = today - timedelta(weeks=4)
        
        progress = self.get_queryset().filter(week_start__gte=four_weeks_ago)
        serializer = self.get_serializer(progress, many=True)
        return Response(serializer.data)


class UserPlanViewSet(viewsets.ModelViewSet):
    """
    API endpoints for user subscription plans
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserPlanSerializer

    def get_queryset(self):
        # Handle swagger schema generation
        if getattr(self, 'swagger_fake_view', False):
            return UserPlan.objects.none()
        return UserPlan.objects.filter(user=self.request.user)

    def get_object(self):
        try:
            return self.request.user.plan
        except UserPlan.DoesNotExist:
            return UserPlan.objects.create(
                user=self.request.user,
                plan_type=UserPlan.PlanType.FREE
            )

    @action(detail=False, methods=['get'])
    def my_plan(self, request):
        """Get current user's plan"""
        plan = self.get_object()
        serializer = self.get_serializer(plan)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def upgrade(self, request):
        """Upgrade to a different plan"""
        plan_type = request.data.get('plan_type', UserPlan.PlanType.PRO)
        plan = self.get_object()
        plan.plan_type = plan_type
        plan.save()
        
        serializer = self.get_serializer(plan)
        return Response(serializer.data)


class NotificationViewSet(viewsets.ModelViewSet):
    """
    API endpoints for user notifications
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = NotificationSerializer
    
    def get_queryset(self):
        # Handle swagger schema generation
        if getattr(self, 'swagger_fake_view', False):
            return Notification.objects.none()
        
        queryset = Notification.objects.filter(user=self.request.user)
        
        # Filter by type if provided
        notification_type = self.request.query_params.get('type', None)
        if notification_type:
            queryset = queryset.filter(type=notification_type)
        
        # Filter by read status if provided
        is_read = self.request.query_params.get('is_read', None)
        if is_read is not None:
            queryset = queryset.filter(is_read=is_read.lower() == 'true')
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        """Get count of unread notifications"""
        count = Notification.objects.filter(
            user=request.user,
            is_read=False
        ).count()
        return Response({'unread_count': count})
    
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Mark a single notification as read"""
        notification = self.get_object()
        notification.mark_as_read()
        serializer = self.get_serializer(notification)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        """Mark all notifications as read"""
        notification_type = request.data.get('type', None)
        
        queryset = Notification.objects.filter(
            user=request.user,
            is_read=False
        )
        
        # If type specified, only mark that type as read
        if notification_type:
            queryset = queryset.filter(type=notification_type)
        
        updated_count = queryset.update(
            is_read=True,
            read_at=timezone.now()
        )
        
        return Response({
            'message': f'Marked {updated_count} notifications as read',
            'count': updated_count
        })
    
    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """Get notifications grouped by type with counts"""
        user = request.user
        
        types_data = []
        for type_choice in Notification.NotificationType.choices:
            type_value = type_choice[0]
            type_label = type_choice[1]
            
            total = Notification.objects.filter(
                user=user,
                type=type_value
            ).count()
            
            unread = Notification.objects.filter(
                user=user,
                type=type_value,
                is_read=False
            ).count()
            
            types_data.append({
                'type': type_value,
                'label': type_label,
                'total': total,
                'unread': unread
            })
        
        # Add "all" category
        all_total = Notification.objects.filter(user=user).count()
        all_unread = Notification.objects.filter(user=user, is_read=False).count()
        
        return Response({
            'all': {
                'total': all_total,
                'unread': all_unread
            },
            'by_type': types_data
        })
