from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.hashers import make_password
from .models import User
from django.core.cache import cache


class EmailValidationMixin:
    def validate_email(self, email):
        email = email.lower()
        if not User.objects.filter(email=email).exists():
            raise serializers.ValidationError({"email": "The provided email does not exist."})
        return email


class RegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    role = serializers.ChoiceField(choices=User.Role.choices, default=User.Role.USER)
    

    class Meta:
        model = User
        fields = ['name', 'email', 'phone', 'role', 'password']

    def create(self, validated_data):
        validated_data['password'] = make_password(validated_data['password'])
        return super().create(validated_data)


class SendOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()


class VerifyOTPSerializer(EmailValidationMixin, serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField()

    def validate(self, data):
        email = data.get('email').lower()
        otp = data.get('otp')
        user = User.objects.get(email=email)

        if user.otp != otp:
            raise serializers.ValidationError({"otp": "Invalid OTP."})
        if user.is_otp_expired():
            raise serializers.ValidationError({"otp": "OTP has expired."})

        return data


class VerifyEmailOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField()
    

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    device_token = serializers.CharField(required=False)
    device_type = serializers.ChoiceField(
        choices=(("android","Android"), ("ios","iOS"), ("web","Web")),
        required=False,
        default="android"
    )

    def validate(self, attrs):
        email = attrs['email'].lower().strip()
        password = attrs['password']

        user = authenticate(username=email, password=password)
        if not user:
            raise serializers.ValidationError({"detail": "Invalid email or password."})

        attrs['user'] = user
        return attrs


class UserSerializer(serializers.ModelSerializer):
    role = serializers.CharField(source='get_role_display', read_only=True)
    plan = serializers.SerializerMethodField()
    approved_claims_count = serializers.SerializerMethodField()
    image = serializers.ImageField()

    class Meta:
        model = User
        fields = (
            'id', 'name', 'email', 'image', 'phone', 'plan',
            'role', 'approved_claims_count', 'is_active', 'date_joined', 'last_login'
        )
        read_only_fields = ['role', 'email', 'plan', 'is_active', 'date_joined', 'last_login', 'approved_claims_count']

    def get_image(self, obj):
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None

    def get_plan(self, obj):
        """
        Returns the user's plan information from UserPlan model.
        """
        try:
            from apps.core.models import UserPlan
            user_plan = obj.plan
            return {
                'plan_type': user_plan.plan_type,
                'unlimited_analysis': user_plan.unlimited_analysis,
                'priority_support': user_plan.priority_support,
                'advanced_analytics': user_plan.advanced_analytics,
            }
        except UserPlan.DoesNotExist:
            return None
        except Exception:
            return None
    
    def get_approved_claims_count(self, obj):
        """Returns 0 as prize claims feature is not implemented yet."""
        return 0


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)


class PasswordResetSerializer(EmailValidationMixin, serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
