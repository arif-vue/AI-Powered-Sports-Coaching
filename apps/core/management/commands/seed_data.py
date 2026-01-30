from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from apps.core.models import (
    Video, SwingAnalysis, AnalysisImage, Training,
    UserTrainingPlan, TrainingPlanExercise, SkillProgress,
    WeeklyProgress, UserPlan
)

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed database with dummy data for development'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding database...')

        # Create a test user if doesn't exist
        user, created = User.objects.get_or_create(
            email='test@example.com',
            defaults={
                'name': 'Test User',
                'phone': '1234567890',
                'is_active': True
            }
        )
        if created:
            user.set_password('password123')
            user.save()
            self.stdout.write(self.style.SUCCESS(f'Created user: {user.email}'))
        else:
            self.stdout.write(self.style.WARNING(f'User already exists: {user.email}'))

        # Create User Plan
        user_plan, created = UserPlan.objects.get_or_create(
            user=user,
            defaults={
                'plan_type': UserPlan.PlanType.FREE,
                'unlimited_analysis': False,
                'priority_support': False,
                'advanced_analytics': False
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS('Created user plan'))

        # Create Trainings
        training_data = [
            {
                'name': 'Backswing posture drill',
                'description': 'Focus on maintaining proper posture during backswing',
                'difficulty': Training.Difficulty.MEDIUM,
                'duration': 10,
                'icon': 'golf-ball'
            },
            {
                'name': 'Weight transfer practice',
                'description': 'Practice smooth weight transfer from back to front foot',
                'difficulty': Training.Difficulty.EASY,
                'duration': 10,
                'icon': 'weight'
            },
            {
                'name': 'Club head speed drills',
                'description': 'Increase club head speed with focused exercises',
                'difficulty': Training.Difficulty.HARD,
                'duration': 15,
                'icon': 'speed'
            },
            {
                'name': 'Balance exercises',
                'description': 'Improve balance throughout the swing',
                'difficulty': Training.Difficulty.EASY,
                'duration': 5,
                'icon': 'balance'
            }
        ]

        trainings = []
        for data in training_data:
            training, created = Training.objects.get_or_create(
                name=data['name'],
                defaults=data
            )
            trainings.append(training)
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created training: {training.name}'))

        # Create Training Plan
        training_plan, created = UserTrainingPlan.objects.get_or_create(user=user)
        if created:
            for idx, training in enumerate(trainings[:2]):
                TrainingPlanExercise.objects.create(
                    training_plan=training_plan,
                    training=training,
                    order=idx,
                    completed=False
                )
            self.stdout.write(self.style.SUCCESS('Created training plan'))

        # Create Skill Progress
        skills = [
            {'skill_name': 'Backswing', 'progress_percentage': 85},
            {'skill_name': 'Follow Through', 'progress_percentage': 72},
            {'skill_name': 'Balance', 'progress_percentage': 69}
        ]

        for skill_data in skills:
            skill, created = SkillProgress.objects.get_or_create(
                user=user,
                skill_name=skill_data['skill_name'],
                defaults={'progress_percentage': skill_data['progress_percentage']}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created skill: {skill.skill_name}'))

        # Create Weekly Progress
        today = timezone.now().date()
        week_start = today - timedelta(days=today.weekday())
        week_end = week_start + timedelta(days=6)

        weekly_progress, created = WeeklyProgress.objects.get_or_create(
            user=user,
            week_start=week_start,
            defaults={
                'week_end': week_end,
                'average_score': 7.0,
                'total_videos_analyzed': 3,
                'improvement_percent': 23.0
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS('Created weekly progress'))

        # Create a Video
        video, created = Video.objects.get_or_create(
            user=user,
            title='Golf Swing Analysis',
            defaults={
                'description': 'My golf swing from 3/25/2026',
                'status': Video.ProcessingStatus.COMPLETED,
                'progress': 100,
                'duration': 30,
                'processing_started_at': timezone.now() - timedelta(minutes=5),
                'processing_completed_at': timezone.now()
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created video: {video.title}'))

        # Create Swing Analysis
        if not hasattr(video, 'analysis'):
            analysis = SwingAnalysis.objects.create(
                video=video,
                user=user,
                overall_score=7.5,
                backswing_score=8.5,
                downswing_score=7.2,
                follow_through_score=7.2,
                balance_score=6.9,
                key_insight="Your backswing plane has improved by 15° since last week. Keep your left arm straighter for even better results.",
                improvement_tip="Focus on maintaining consistent tempo throughout your swing. Try to complete the backswing at 1.5 seconds.",
                detected_plane="-2.5°",
                club_head_speed=88.5,
                swing_tempo=85.0
            )
            self.stdout.write(self.style.SUCCESS('Created swing analysis'))

            # Create dummy analysis images
            for i in range(3):
                AnalysisImage.objects.create(
                    analysis=analysis,
                    frame_number=i * 30,
                    timestamp=float(i) * 0.5,
                    annotations={
                        'joints': ['shoulder', 'elbow', 'wrist', 'hip', 'knee', 'ankle'],
                        'plane_angle': '-2.5°',
                        'confidence': 0.95 - (i * 0.05),
                        'club_position': f'position_{i}'
                    }
                )
            self.stdout.write(self.style.SUCCESS('Created analysis images'))

        self.stdout.write(self.style.SUCCESS('✅ Database seeding completed!'))
        self.stdout.write(self.style.SUCCESS('\n📋 Test Credentials:'))
        self.stdout.write(self.style.SUCCESS(f'   Email: test@example.com'))
        self.stdout.write(self.style.SUCCESS(f'   Password: password123'))
