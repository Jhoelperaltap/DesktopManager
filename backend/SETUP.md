# Backend Setup Guide

## Quick Start

### 1. Install Dependencies

\`\`\`bash
cd backend
pip install -r requirements.txt
\`\`\`

### 2. Configure Environment

\`\`\`bash
cp .env.example .env
# Edit .env with your database credentials
\`\`\`

### 3. Run Migrations

\`\`\`bash
python manage.py makemigrations
python manage.py migrate
\`\`\`

### 4. Create Superuser

\`\`\`bash
python manage.py createsuperuser
\`\`\`

### 5. Run Development Server

\`\`\`bash
python manage.py runserver 0.0.0.0:8000
\`\`\`

## Database Migrations

### Create migrations for all apps
\`\`\`bash
python manage.py makemigrations accounts agents sessions
\`\`\`

### Apply migrations
\`\`\`bash
python manage.py migrate
\`\`\`

### Show migration status
\`\`\`bash
python manage.py showmigrations
\`\`\`

## Testing

### Run all tests
\`\`\`bash
python manage.py test
\`\`\`

### Run specific app tests
\`\`\`bash
python manage.py test accounts
python manage.py test agents
python manage.py test sessions
\`\`\`

### Run with coverage
\`\`\`bash
pip install coverage
coverage run --source='.' manage.py test
coverage report
coverage html
\`\`\`

## Management Commands

### Create test data
\`\`\`bash
python manage.py shell
\`\`\`

\`\`\`python
from agents.models import Agent
from sessions.models import Session
from django.contrib.auth import get_user_model

User = get_user_model()

# Create test user
user = User.objects.create_user(
    username='tech1',
    email='tech1@example.com',
    password='testpass123',
    first_name='John',
    last_name='Doe'
)

# Create test agents
agent1 = Agent.objects.create(
    hostname='PC-001',
    os='windows',
    os_version='Windows 11 Pro',
    agent_version='1.0.0',
    department='IT',
    location='Office Floor 1'
)

agent2 = Agent.objects.create(
    hostname='PC-002',
    os='macos',
    os_version='macOS 14.0',
    agent_version='1.0.0',
    department='Design',
    location='Office Floor 2'
)
\`\`\`

### Check database connection
\`\`\`bash
python manage.py dbshell
\`\`\`

### Collect static files (production)
\`\`\`bash
python manage.py collectstatic --noinput
\`\`\`

## API Endpoints

### Authentication
- `POST /api/auth/login/` - Login with username/password
- `POST /api/auth/logout/` - Logout
- `POST /api/auth/refresh/` - Refresh JWT token
- `POST /api/auth/signalling-token/` - Get ephemeral token for signalling
- `POST /api/auth/mfa/setup/` - Setup MFA
- `POST /api/auth/mfa/verify/` - Verify MFA code

### Agents
- `GET /api/agents/agents/` - List all agents
- `POST /api/agents/agents/` - Create agent
- `GET /api/agents/agents/{id}/` - Get agent details
- `PUT /api/agents/agents/{id}/` - Update agent
- `DELETE /api/agents/agents/{id}/` - Delete agent
- `POST /api/agents/agents/register/` - Register new agent
- `POST /api/agents/agents/{id}/heartbeat/` - Update heartbeat
- `GET /api/agents/agents/{id}/metadata_history/` - Get metadata history
- `GET /api/agents/agents/stats/` - Get agent statistics

### Sessions
- `GET /api/sessions/sessions/` - List all sessions
- `POST /api/sessions/sessions/` - Create session
- `GET /api/sessions/sessions/{id}/` - Get session details
- `PUT /api/sessions/sessions/{id}/` - Update session
- `POST /api/sessions/sessions/{id}/start/` - Start session
- `POST /api/sessions/sessions/{id}/end/` - End session
- `GET /api/sessions/sessions/{id}/events/` - Get session events
- `POST /api/sessions/sessions/{id}/log_event/` - Log event
- `GET /api/sessions/sessions/stats/` - Get session statistics
- `GET /api/sessions/sessions/active/` - Get active sessions

## Production Deployment

### 1. Set environment variables
\`\`\`bash
export DEBUG=False
export DJANGO_SECRET_KEY='your-secret-key'
export ALLOWED_HOSTS='yourdomain.com,www.yourdomain.com'
export DATABASE_URL='postgresql://user:pass@host:5432/dbname'
\`\`\`

### 2. Use production WSGI server
\`\`\`bash
pip install gunicorn
gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4
\`\`\`

### 3. Setup with systemd (Linux)
Create `/etc/systemd/system/remote-desktop-backend.service`:

\`\`\`ini
[Unit]
Description=Remote Desktop Backend
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/opt/remote-desktop/backend
Environment="PATH=/opt/remote-desktop/venv/bin"
ExecStart=/opt/remote-desktop/venv/bin/gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4

[Install]
WantedBy=multi-user.target
\`\`\`

\`\`\`bash
sudo systemctl enable remote-desktop-backend
sudo systemctl start remote-desktop-backend
\`\`\`

## Troubleshooting

### Database connection errors
- Check DATABASE_URL in .env
- Verify PostgreSQL is running
- Test connection: `psql -h localhost -U postgres -d remote_desktop`

### Migration conflicts
\`\`\`bash
python manage.py migrate --fake-initial
\`\`\`

### Reset database (development only)
\`\`\`bash
python manage.py flush
python manage.py migrate
\`\`\`

### Clear cache
\`\`\`bash
python manage.py shell
\`\`\`
\`\`\`python
from django.core.cache import cache
cache.clear()
