from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.core.models import Notification, Video, SwingAnalysis, Training
from django.utils import timezone
from datetime import timedelta

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed notification data for testing'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding notification data...')
        
        # Get test user
        user = User.objects.filter(email='test@example.com').first()
        if not user:
            self.stdout.write(self.style.ERROR('Test user not found. Please run seed_data first.'))
            return
        
        # Delete existing notifications
        Notification.objects.filter(user=user).delete()
        
        # Get related objects
        latest_analysis = SwingAnalysis.objects.filter(user=user).first()
        training = Training.objects.first()
        
        # Create notifications
        notifications_data = [
            {
                'type': 'feedback',
                'title': 'Your swing analysis is ready!',
                'message': 'Your swing from 18m ago has been analyzed. Check out your results.',
                'is_read': False,
                'created_at': timezone.now() - timedelta(minutes=18),
                'analysis': latest_analysis,
            },
            {
                'type': 'training',
                'title': 'Time to practice your backswing drill',
                'message': 'Complete your backswing posture drill for today.',
                'is_read': False,
                'created_at': timezone.now() - timedelta(hours=1),
                'training': training,
            },
            {
                'type': 'feedback',
                'title': "Congrats! You've improved your swing score by 15%",
                'message': 'Your backswing has shown significant improvement since last week.',
                'is_read': False,
                'created_at': timezone.now() - timedelta(days=1),
            },
            {
                'type': 'system',
                'title': 'Welcome to Golf Swing Coach!',
                'message': 'Get started by uploading your first swing video.',
                'is_read': True,
                'created_at': timezone.now() - timedelta(days=7),
                'read_at': timezone.now() - timedelta(days=5),
            },
            {
                'type': 'feedback',
                'title': 'Weekly progress report ready',
                'message': 'Check out your progress from this week. You analyzed 3 videos!',
                'is_read': True,
                'created_at': timezone.now() - timedelta(days=3),
                'read_at': timezone.now() - timedelta(days=2),
            },
        ]
        
        for notif_data in notifications_data:
            Notification.objects.create(
                user=user,
                **notif_data
            )
        
        self.stdout.write(self.style.SUCCESS(f'✅ Created {len(notifications_data)} notifications'))
        
        # Show summary
        unread_count = Notification.objects.filter(user=user, is_read=False).count()
        self.stdout.write(f'   - Unread: {unread_count}')
        self.stdout.write(f'   - Feedback: {Notification.objects.filter(user=user, type="feedback").count()}')
        self.stdout.write(f'   - Training: {Notification.objects.filter(user=user, type="training").count()}')
        self.stdout.write(f'   - System: {Notification.objects.filter(user=user, type="system").count()}')
