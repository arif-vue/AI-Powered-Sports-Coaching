from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    HomePageViewSet, VideoViewSet, SwingAnalysisViewSet,
    AnalysisImageViewSet, TrainingViewSet, UserTrainingPlanViewSet,
    SkillProgressViewSet, WeeklyProgressViewSet, UserPlanViewSet,
    NotificationViewSet
)

app_name = 'core'

router = DefaultRouter()
router.register(r'home', HomePageViewSet, basename='home')
router.register(r'videos', VideoViewSet, basename='video')
router.register(r'analyses', SwingAnalysisViewSet, basename='analysis')
router.register(r'analysis-images', AnalysisImageViewSet, basename='analysis-image')
router.register(r'trainings', TrainingViewSet, basename='training')
router.register(r'training-plans', UserTrainingPlanViewSet, basename='training-plan')
router.register(r'skills', SkillProgressViewSet, basename='skill')
router.register(r'weekly-progress', WeeklyProgressViewSet, basename='weekly-progress')
router.register(r'plans', UserPlanViewSet, basename='plan')
router.register(r'notifications', NotificationViewSet, basename='notification')

urlpatterns = [
    path('', include(router.urls)),
]
