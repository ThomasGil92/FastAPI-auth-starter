# FastAPI Authentication Starter

A production-ready FastAPI starter template with JWT authentication and role-based access control (RBAC).

## Features

- 🔐 **JWT Authentication** - Secure token-based authentication using JSON Web Tokens
- 👥 **Role-Based Access Control (RBAC)** - Fine-grained permission management
- 🔒 **Secure Password Hashing** - Argon2 algorithm for password security
- 🗄️ **Async Database** - SQLAlchemy with async support (SQLite/aiosqlite)
- 📝 **Pydantic Validation** - Request/response validation with Pydantic schemas
- 🏗️ **Clean Architecture** - Organized codebase with separation of concerns

## Tech Stack

- **FastAPI** - Modern, fast web framework
- **SQLAlchemy 2.0** - Async ORM for database operations
- **PyJWT** - JWT token encoding/decoding
- **pwdlib** - Secure password hashing with Argon2
- **Pydantic** - Data validation and settings management
- **aiosqlite** - Async SQLite driver

## Project Structure

```
fastAPI/
├── config.py                    # Application settings and environment variables
├── database.py                  # Database engine and session management
├── main.py                      # FastAPI application and API endpoints
├── dependencies/
│   └── auth.py                  # Authentication and authorization dependencies
├── models/
│   ├── role.py                  # Role SQLAlchemy model
│   └── user.py                  # User SQLAlchemy model
├── repositories/
│   ├── role_repository.py       # Role data access layer
│   └── user_repository.py       # User data access layer
└── schemas/
    ├── role.py                  # Role Pydantic schemas
    └── user.py                  # User Pydantic schemas
```

## Installation

### Prerequisites

- Python 3.10+
- pip

### Setup

1. **Clone the repository**

```bash
git clone <repository-url>
cd fastAPI
```

2. **Create a virtual environment**

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Create a `.env` file**

```bash
touch .env
```

Add the following configuration:

```env
SECRET_KEY=your-secret-key-here-change-this-in-production
ALGORITHM=HS256
```

**⚠️ Important**: Generate a secure secret key for production:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

## Usage

### Start the Server

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

### Interactive API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Authentication

#### Register a New User

```http
POST /register
Content-Type: application/json

{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "securepassword123",
  "role": "user"
}
```

**Note**: The role must exist in the database before registering a user.

#### Login (Get Access Token)

```http
POST /token
Content-Type: application/x-www-form-urlencoded

username=john@example.com&password=securepassword123
```

**Response**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### User Endpoints

#### Get Current User

```http
GET /users/me/
Authorization: Bearer <access_token>
```

### Role Management

#### Create a Role (Admin Only)

```http
POST /roles
Authorization: Bearer <admin_access_token>
Content-Type: application/json

{
  "name": "admin"
}
```

### Protected Routes

#### Admin Route Example

```http
GET /admin
Authorization: Bearer <admin_access_token>
```

## Authentication Flow

1. **User Registration**
   - User submits registration data (username, email, password, role)
   - Password is hashed using Argon2
   - User is stored in the database

2. **Login**
   - User submits email and password
   - Credentials are verified against the database
   - JWT token is generated with 30-minute expiration
   - Token is returned to the client

3. **Accessing Protected Routes**
   - Client includes token in Authorization header: `Bearer <token>`
   - Server validates token and extracts user information
   - User's role is checked for required permissions
   - Request is processed or rejected based on authorization

## Role-Based Access Control

### Creating Roles

Before registering users, create the necessary roles:

```bash
# First, create an admin user manually or through a seed script
# Then use the admin token to create roles
```

### Using Role Protection

Protect endpoints with the `require_role` dependency:

```python
from dependencies.auth import require_role

@app.get("/admin-only")
async def admin_only_route(user=Depends(require_role("admin"))):
    return {"message": "Admin access granted"}
```

### Available Dependencies

- `get_current_user` - Get authenticated user from token
- `get_current_active_user` - Get active authenticated user
- `require_role(role_name)` - Require specific role for access

## Database

### SQLite Database

By default, the application uses SQLite with the async driver `aiosqlite`. The database file `database.db` is created automatically on first run.

### Changing Database

To use PostgreSQL or MySQL, update `database.py`:

```python
# PostgreSQL
DATABASE_URL = "postgresql+asyncpg://user:password@localhost/dbname"

# MySQL
DATABASE_URL = "mysql+aiomysql://user:password@localhost/dbname"
```

### Database Migrations

For production, consider using Alembic for database migrations:

```bash
pip install alembic
alembic init alembic
```

## Security Best Practices

### ✅ Implemented

- ✅ Password hashing with Argon2 (industry standard)
- ✅ JWT token-based authentication
- ✅ Token expiration (30 minutes)
- ✅ Role-based access control
- ✅ Environment variable configuration

### 🔧 Recommended for Production

- 🔧 Use HTTPS in production
- 🔧 Implement refresh tokens for better UX
- 🔧 Add rate limiting to prevent brute force attacks
- 🔧 Implement token blacklisting for logout
- 🔧 Add CORS middleware for frontend integration
- 🔧 Use a production database (PostgreSQL, MySQL)
- 🔧 Implement proper logging and monitoring
- 🔧 Add input validation and sanitization
- 🔧 Implement account lockout after failed attempts

## Development

### Adding New Endpoints

1. Define Pydantic schemas in `schemas/`
2. Create SQLAlchemy models in `models/`
3. Implement repository functions in `repositories/`
4. Add endpoint in `main.py`

### Example: Adding a Protected Endpoint

```python
@app.get("/protected")
async def protected_route(
    current_user: User = Depends(get_current_active_user)
):
    return {"message": f"Hello {current_user.username}"}
```

## Testing

### Manual Testing with cURL

**Register a user**:
```bash
curl -X POST "http://localhost:8000/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "testpass123",
    "role": "user"
  }'
```

**Login**:
```bash
curl -X POST "http://localhost:8000/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test@example.com&password=testpass123"
```

**Access protected route**:
```bash
curl -X GET "http://localhost:8000/users/me/" \
  -H "Authorization: Bearer <your_token_here>"
```

## Troubleshooting

### Common Issues

**Issue**: `Could not validate credentials`
- **Solution**: Check if token is expired or invalid. Login again to get a new token.

**Issue**: `Insufficient permissions`
- **Solution**: User doesn't have the required role. Check user's role in database.

**Issue**: `User already exists`
- **Solution**: Email or username is already registered. Use different credentials.

**Issue**: `Role doesn't exist`
- **Solution**: Create the role first using an admin account.

## License

MIT License - Feel free to use this starter for your projects.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For issues and questions, please open an issue on the repository.
