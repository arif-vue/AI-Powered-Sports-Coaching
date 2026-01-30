from rest_framework.decorators import *
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from datetime import timedelta
from rest_framework.permissions import *
from rest_framework_simplejwt.authentication import JWTAuthentication
from .serializers import *
from .models import User
from .utils import send_email, get_tokens_for_user
from django.utils.timezone import now
from drf_yasg.utils import swagger_auto_schema
from django.db.models import Q
# from apps.subscriptions.models import Subscription  # TODO: Uncomment when subscriptions app is added
# from apps.notifications.models import DeviceToken  # TODO: Uncomment when notifications app is added
from django.shortcuts import get_object_or_404
from django.core.cache import cache



# Create your views here.
# @swagger_auto_schema(method='post', request_body=RegistrationSerializer, tags=['Accounts'])
# @permission_classes([AllowAny])
# @api_view(['POST'])
# def signup_step1(request):
#     serializer = RegistrationSerializer(data=request.data)
#     serializer.is_valid(raise_exception=True)
    
#     validated_data = serializer.validated_data
#     email = validated_data['email']
#     name = validated_data['name']

#     cache.set(f'pending_user_{email}', validated_data, timeout=300)

#     otp = send_email([email], name)

#     cache.set(f'otp_{email}', otp, timeout=300)
#     return Response({"message": "OTP sent to your email."}, status=status.HTTP_200_OK)


# @swagger_auto_schema(method='post', request_body=RegistrationSerializer, tags=['Accounts'])
# @permission_classes([AllowAny])
# @api_view(['POST'])
# def signup_step1(request):
#     print("Received request data:", request.data)

#     serializer = RegistrationSerializer(data=request.data)
#     print("Serializer initialized.")

#     if serializer.is_valid():
#         print("Serializer is valid.")
#         validated_data = serializer.validated_data
#         print("Validated data:", validated_data)

#         email = validated_data.get('email')
#         name = validated_data.get('name')
#         print(f"Email: {email}, Name: {name}")

#         # Save pending user data to cache
#         cache_key_user = f'pending_user_{email}'
#         cache.set(cache_key_user, validated_data, timeout=300)
#         print(f"Pending user cached with key: {cache_key_user}")

#         # Send OTP email
#         otp = send_email([email], name)
#         print(f"OTP sent: {otp}")

#         # Save OTP to cache
#         cache_key_otp = f'otp_{email}'
#         cache.set(cache_key_otp, otp, timeout=300)
#         print(f"OTP cached with key: {cache_key_otp}")

#         return Response({"message": "OTP sent to your email."}, status=status.HTTP_200_OK)
#     else:
#         print("Serializer errors:", serializer.errors)
#         return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


@swagger_auto_schema(method='post', request_body=RegistrationSerializer, tags=['Accounts'])
@permission_classes([AllowAny])
@api_view(['POST'])
def signup_step1(request):
    serializer = RegistrationSerializer(data=request.data)

    if serializer.is_valid():
        validated_data = serializer.validated_data
        email = validated_data.get('email')
        name = validated_data.get('name')

        if User.objects.filter(email=email).exists():
            return Response({"error": "User with this email already exists."}, status=status.HTTP_400_BAD_REQUEST)

        cache_key_user = f'pending_user_{email}'
        cache.set(cache_key_user, validated_data, timeout=300)

        try:
            otp = send_email([email], name)
        except Exception as e:
            cache.delete(cache_key_user)
            return Response({"error": "Failed to send OTP."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        cache_key_otp = f'otp_{email}'
        cache.set(cache_key_otp, otp, timeout=300)

        return Response({"message": "OTP sent to your email."}, status=status.HTTP_200_OK)
    else:
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


@swagger_auto_schema(method='post', request_body=VerifyEmailOTPSerializer, tags=['Accounts'])
@permission_classes([AllowAny])
@api_view(['POST'])
def signup_step2(request):
    serializer = VerifyEmailOTPSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    email = serializer.validated_data['email']
    otp = serializer.validated_data['otp']

    cached_data = cache.get(f'pending_user_{email}')
    cached_otp = cache.get(f'otp_{email}')
    
    if cached_otp is None or str(cached_otp) != str(otp):
        return Response({"detail": "Invalid or expired OTP."}, status=status.HTTP_400_BAD_REQUEST)

    registration_serializer = RegistrationSerializer(data=cached_data)
    registration_serializer.is_valid(raise_exception=True)
    registration_serializer.save()

    cache.delete(f'pending_user_{email}')
    cache.delete(f'otp_{email}')

    return Response({"message": "You have signed up successfully."}, status=status.HTTP_201_CREATED)



# @swagger_auto_schema(method='post', request_body=SendOTPSerializer, tags=['Accounts'])
# @api_view(['POST'])
# def send_otp(request):
#     serializer = SendOTPSerializer(data=request.data)
#     if serializer.is_valid():
#         try:
#             user = User.objects.get(email=serializer.validated_data['email'])
#             otp = send_email([user.email], user.name)
#             user.otp = otp
#             user.otp_expiry = timezone.now() + timedelta(minutes=2)
#             user.save()
#             return Response({"message": "An OTP has been sent to your email.", "otp": otp}, status=status.HTTP_200_OK)
#         except User.DoesNotExist:
#             return Response({"detail": "No account found with this email address."}, status=status.HTTP_404_NOT_FOUND)
#     return Response({"detail": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


@swagger_auto_schema(method='post', request_body=SendOTPSerializer, tags=['Accounts'])
@api_view(['POST'])
def send_otp(request):
    serializer = SendOTPSerializer(data=request.data)
    if not serializer.is_valid():
        return Response({"error": "Invalid request data."}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user = User.objects.get(email=serializer.validated_data['email'])
    except User.DoesNotExist:
        return Response({"error": "No user found with this email."}, status=status.HTTP_404_NOT_FOUND)

    try:
        otp = send_email([user.email], user.name)
        user.otp, user.otp_expiry = otp, timezone.now() + timedelta(minutes=2)
        user.save()
    except Exception as e:
        return Response({"error": f"Failed to send OTP. for {e}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    return Response({"message": "OTP sent successfully.", "otp": otp}, status=status.HTTP_200_OK)


@swagger_auto_schema(method='post', request_body=VerifyOTPSerializer, tags=['Accounts'])
@api_view(['POST'])
def verify_otp(request):
    serializer = VerifyOTPSerializer(data=request.data)
    if serializer.is_valid():
        email = serializer.validated_data.get('email')
        otp = serializer.validated_data.get('otp')

        try:
            user = User.objects.get(email=email)

            if user.otp != otp:
                return Response({"detail": "Invalid OTP. Please try again."}, status=status.HTTP_400_BAD_REQUEST)

            if user.otp_expiry and now() > user.otp_expiry:
                return Response({"detail": "OTP has expired. Please request a new one."}, status=status.HTTP_400_BAD_REQUEST)

            user.otp = None
            user.otp_expiry = None
            user.save()

            return Response({
                "message": "OTP verified successfully.",
                "data": UserSerializer(user, context={'request': request}).data
            }, status=status.HTTP_200_OK)

        except User.DoesNotExist:
            return Response({"detail": "No account found with this email."}, status=status.HTTP_404_NOT_FOUND)

    return Response({"detail": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


@swagger_auto_schema(method='post', request_body=LoginSerializer, tags=['Accounts'])
@api_view(['POST'])
@permission_classes([AllowAny])
def signin(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    user = serializer.validated_data['user']
    device_token = serializer.validated_data.get('device_token')
    device_type = serializer.validated_data.get('device_type', 'android')
    
    user.last_login = now()
    user.save(update_fields=['last_login'])

    # TODO: Uncomment when notifications app is added
    # if device_token:
    #     DeviceToken.objects.update_or_create(
    #         user=user,
    #         token=device_token,
    #         defaults={"device_type": device_type}
    #     )

    tokens = get_tokens_for_user(user)

    return Response({"message": "Logged in successfully", **tokens}, status=status.HTTP_200_OK)


@swagger_auto_schema(method='get', tags=['Accounts'])
@api_view(['GET'])
@permission_classes([IsAuthenticated])
@authentication_classes([JWTAuthentication])
def get_profile(request):
    serializer = UserSerializer(request.user, context={'request': request})
    return Response(serializer.data, status=status.HTTP_200_OK)


@swagger_auto_schema(method='patch', request_body=UserSerializer, tags=['Accounts'])
@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
@authentication_classes([JWTAuthentication])
def update_profile(request):
    serializer = UserSerializer(request.user, data=request.data, partial=True, context={'request': request})
    serializer.is_valid()
    serializer.save()
    return Response({"message": "Profile updated successfully.", "data": serializer.data}, status=status.HTTP_200_OK)


@swagger_auto_schema(method='post', request_body=ChangePasswordSerializer, tags=['Accounts'])
@api_view(['POST'])
@permission_classes([IsAuthenticated])
@authentication_classes([JWTAuthentication])
def change_password(request):
    user = request.user
    serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        old_password = serializer.validated_data.get('old_password')
        new_password = serializer.validated_data.get('new_password')
        if not user.check_password(old_password):
            return Response({"detail": "Incorrect old password."}, status=status.HTTP_400_BAD_REQUEST)
        user.set_password(new_password)
        user.save()
        return Response({"message": "Password changed successfully."}, status=status.HTTP_200_OK)
    return Response({"detail": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


@swagger_auto_schema(method='post', request_body=PasswordResetSerializer, tags=['Accounts'])
@api_view(['POST'])
def password_reset(request):
    serializer = PasswordResetSerializer(data=request.data)
    if serializer.is_valid():
        email = serializer.validated_data.get('email')
        try:
            user = User.objects.get(email=email)
            password = serializer.validated_data.get('password')
            user.set_password(password)
            user.save()
            return Response({"message": "Your password has been reset successfully."}, status=status.HTTP_200_OK)
        except User.DoesNotExist:
            return Response({"detail": "No account found with this email address."}, status=status.HTTP_404_NOT_FOUND)
    return Response({"detail": "Invalid input. Please check the data provided."}, status=status.HTTP_400_BAD_REQUEST)


@swagger_auto_schema(method='get', tags=['Accounts'])
@api_view(['GET'])
@permission_classes([IsAdminUser])
@authentication_classes([JWTAuthentication])
def users(request):
    search = request.GET.get("search", "")
    plan_type = request.GET.get("plan_type", "").lower()

    users = User.objects.all()

    if plan_type in ["standard", "premium"]:
        subscriptions = Subscription.objects.filter(
            status='active',
            plan__plan_type__iexact=plan_type
        )
        user_ids = subscriptions.values_list("user_id", flat=True).distinct()
        users = users.filter(id__in=user_ids)

    if search:
        users = users.filter(
            Q(name__icontains=search) |
            Q(email__icontains=search) |
            Q(phone__icontains=search)
        )

    serializer = UserSerializer(users, many=True, context={'request': request})
    return Response(serializer.data, status=status.HTTP_200_OK)


@swagger_auto_schema(method='get', tags=['Accounts'])
@api_view(['GET'])
@permission_classes([IsAdminUser])
@authentication_classes([JWTAuthentication])
def user_detail(request, user_id):
    user = get_object_or_404(User, id=user_id)
    serializer = UserSerializer(user, context={'request': request})
    return Response(serializer.data, status=status.HTTP_200_OK)


@swagger_auto_schema(method='patch', request_body=UserSerializer, tags=['Accounts'])
@api_view(['PATCH'])
@permission_classes([IsAdminUser])
@authentication_classes([JWTAuthentication])
def user_update(request, user_id):
    user = get_object_or_404(User, id=user_id)
    serializer = UserSerializer(user, data=request.data, partial=True, context={'request': request})
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data, status=status.HTTP_200_OK)


@swagger_auto_schema(method='delete', tags=['Accounts'])
@api_view(['DELETE'])
@permission_classes([IsAdminUser])
@authentication_classes([JWTAuthentication])
def user_delete(request, user_id):
    user = get_object_or_404(User, id=user_id)
    user.delete()
    return Response({"message": "User deleted successfully."}, status=status.HTTP_200_OK)
    