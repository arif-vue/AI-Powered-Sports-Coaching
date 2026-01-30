# Coach App Backend

A Django REST Framework backend for the Coach App.

## Features

- Django 6.0.1
- Django REST Framework
- JWT Authentication (djangorestframework-simplejwt)
- Custom User Model with OTP support
- API Documentation (Swagger/ReDoc via drf-yasg)
- CORS headers support
- PostgreSQL ready (with SQLite as default)
- Environment-based configuration
- Virtual environment setup
- User management endpoints (signup, login, profile, password management)

## Prerequisites

- Python 3.12+
- pip

## Installation

1. Clone the repository:
```bash
cd /home/riyadh/project/Coach_App_Backend
```

2. Create a virtual environment and activate it:
```bash
python -m venv .venv
source .venv/bin/activate  # On Linux/Mac
# or
.venv\Scripts\activate  # On Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Run migrations:
```bash
python manage.py migrate
```

6. Create a superuser:
```bash
python manage.py createsuperuser
```

7. Seed the database with test data (Optional):
```bash
# Add core app data (users, videos, analyses, trainings, etc.)
python manage.py seed_data

# Add notification test data
python manage.py seed_notifications
```

This will create:
- Test user (email: `test@example.com`, password: `password123`)
- Sample videos and swing analyses
- Training programs and plans
- User skills and weekly progress
- Sample notifications

8. Run the development server:
```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/`

## Project Structure

```
Coach_App_Backend/
├── apps/
│   └── accounts/        # User authentication and management
│       ├── migrations/  # Database migrations
│       ├── models.py    # Custom User model
│       ├── serializers.py
│       ├── views.py     # Authentication endpoints
│       ├── urls.py      # Account URLs
│       ├── admin.py     # Admin configuration
│       └── utils.py     # Helper functions (email, tokens)
├── config/              # Project settings and configuration
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py     # Main settings file
│   ├── urls.py         # URL routing
│   └── wsgi.py
├── media/              # User uploaded files
│   └── users/          # User profile images
├── .venv/              # Virtual environment
├── manage.py           # Django management script
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variables template
├── .gitignore         # Git ignore rules
└── README.md          # This file
```

## Development

### Running Tests
```bash
python manage.py test
```

### Creating a New App
```bash
python manage.py startapp app_name
```

### Making Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Management Commands

**Seed Database with Test Data:**
```bash
# Seed core app data (creates test user, videos, analyses, trainings, skills, etc.)
python manage.py seed_data

# Seed notification data (creates sample notifications for testing)
python manage.py seed_notifications
```

**Test Credentials (after running seed_data):**
- Email: `test@example.com`
- Password: `password123`

These commands are useful for:
- Quick setup of development environment
- Testing API endpoints with sample data
- Demo purposes

## API Documentation

API documentation is available at:
- Swagger UI: `http://localhost:8000/swagger/`
- ReDoc: `http://localhost:8000/redoc/`
- Admin panel: `http://localhost:8000/admin/`

### Available Endpoints

**Authentication:**
- `POST /api/accounts/signup/step1/` - Register new user (step 1)
- `POST /api/accounts/signup/step2/` - Complete registration (step 2)
- `POST /api/accounts/send-otp/` - Send OTP to email
- `POST /api/accounts/verify-otp/` - Verify OTP
- `POST /api/accounts/login/` - User login
- `POST /api/accounts/change-password/` - Change password
- `POST /api/accounts/reset-password/` - Reset password

**User Profile:**
- `GET /api/accounts/profile/` - Get current user profile
- `PUT /api/accounts/profile/update/` - Update user profile

**User Management (Admin):**
- `GET /api/accounts/users/` - List all users
- `GET /api/accounts/users/<id>/` - Get user details
- `PUT /api/accounts/users/<id>/update/` - Update user
- `DELETE /api/accounts/users/<id>/delete/` - Delete user

## Environment Variables

See `.env.example` for all available configuration options:

- `SECRET_KEY`: Django secret key
- `DEBUG`: Debug mode (True/False)
- `ALLOWED_HOSTS`: Comma-separated list of allowed hosts
- `DB_ENGINE`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`: Database configuration
- `EMAIL_BACKEND`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS`: Email configuration for OTP
- `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL`: Email credentials
- `CORS_ALLOWED_ORIGINS`: Comma-separated list of allowed CORS origins

## License

[Add your license here]
