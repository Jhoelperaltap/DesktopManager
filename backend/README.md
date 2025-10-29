# Backend - Remote Desktop Support System

Django REST Framework backend for user authentication, JWT token issuance, and system management.

## Features

- **User Authentication**: Login with username/password
- **Multi-Factor Authentication (MFA)**: TOTP-based 2FA
- **JWT Token Management**: Standard access/refresh tokens
- **Signalling Tokens**: Ephemeral tokens for WebSocket connections
- **Agent Management**: Register and track remote agents
- **Session Tracking**: Monitor active support sessions
- **Role-Based Access Control (RBAC)**: Granular permissions

## Installation

\`\`\`bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your configuration
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
\`\`\`

## API Endpoints

### Authentication

- `POST /api/auth/login/` - Login with credentials
- `POST /api/auth/token/refresh/` - Refresh access token
- `GET /api/auth/profile/` - Get current user profile

### Signalling Tokens

- `POST /api/auth/signalling-token/` - Issue ephemeral token for viewer
- `POST /api/auth/agent-token/` - Issue token for agent registration

### MFA

- `POST /api/auth/mfa/setup/` - Setup MFA (returns QR code)
- `POST /api/auth/mfa/verify/` - Verify and activate MFA

## Token Types

### Standard JWT (Access Token)
- Lifetime: 1 hour
- Used for: API authentication
- Algorithm: RS256 (production) / HS256 (dev)

### Signalling Token (Ephemeral)
- Lifetime: 5-15 minutes
- Used for: WebSocket authentication
- Algorithm: RS256 (production) / HS256 (dev)
- Claims: user_id, role, agent_id, permissions

## Security

### Production Checklist

- [ ] Use RS256 with RSA key pair
- [ ] Store private keys in vault/HSM
- [ ] Enable HTTPS/TLS
- [ ] Configure CORS properly
- [ ] Enable MFA for all users
- [ ] Set strong SECRET_KEY
- [ ] Use environment variables
- [ ] Enable rate limiting
- [ ] Configure secure session cookies

### Generating RSA Keys

\`\`\`bash
# Generate private key
openssl genrsa -out private_key.pem 4096

# Extract public key
openssl rsa -in private_key.pem -pubout -out public_key.pem

# For environment variables (single line)
awk 'NF {sub(/\r/, ""); printf "%s\\n",$0;}' private_key.pem
\`\`\`

## Development

\`\`\`bash
python manage.py runserver
python manage.py test
python manage.py makemigrations
python manage.py migrate
\`\`\`

## License

MIT
