from django.urls import path
from .views import *


# Include your URL patterns here.
urlpatterns = [
    path('signup/step1/', signup_step1, name='signup-step1'),
    path('signup/step2/', signup_step2, name='signup-step2'),
    path('send-otp/', send_otp, name='send_otp'),
    path('verify-otp/', verify_otp, name='verify_otp'),
    path('login/', signin, name='login'),
    path('profile/', get_profile, name='get-profile'),
    path('profile/update/', update_profile, name='update-profile'),
    path('change-password/', change_password, name='change_password'),
    path('reset-password/', password_reset, name='password_reset'),
    path('users/', users, name='users'),
    path('users/<int:user_id>/', user_detail, name='user_detail'),
    path('users/<int:user_id>/update/', user_update, name='user_update'),
    path('users/<int:user_id>/delete/', user_delete, name='user_delete'),
]