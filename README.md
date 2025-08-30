# Classmate App

A FastAPI application for connecting primary school students with their teachers and parents.

## Features

- **FastAPI** web framework with automatic API documentation
- **JWT Authentication** with OAuth2 password flow
- **Role-based Access Control** (teacher, parent, student)
- **Teacher Admin Privileges** - All teachers have administrative access
- **Student-Parent Relationships** - Link students to their parents
- **Student-Teacher Relationships** - Assign students to teachers/classes
- **Class Management** - Create and manage school classes
- **Messaging System** - Communication between teachers, parents, and students
- **PostgreSQL Database** with SQLAlchemy ORM
- **Password Security** with bcrypt hashing
- **Comprehensive API Documentation** via Swagger UI

## Setup Instructions

### 1. Create and Activate Conda Environment

```bash
# Create environment from environment.yml
conda env create -f environment.yml

# Activate the environment
conda activate classmate_app
```

### 2. Database Setup

Make sure you have PostgreSQL running and create a database:

```sql
CREATE DATABASE classmate_app;
```

### 3. Environment Variables

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql://username:password@localhost/classmate_app
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### 4. Initialize Database

```bash
# Create database tables
python create_db.py

# Create admin user
python create_admin.py
```

### 5. Run the Application

```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

The application will be available at:
- **API**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

## API Endpoints

### Public Endpoints
- `GET /` - Root endpoint
- `GET /health` - Health check
- `GET /health/db` - Database health check
- `POST /auth/register` - User registration
- `POST /auth/login` - User login

### Protected Endpoints
- `POST /auth/logout` - User logout
- `GET /users/me` - Get current user info
- `GET /users/{user_id}` - Get user by ID (with permission checks)

### Teacher-Only Endpoints (Admin Privileges)
- `GET /teacher/users` - Get all users
- `POST /relationships/student-parent` - Link student to parent
- `POST /relationships/student-teacher` - Link student to teacher
- `GET /parents` - Get all parents
- `POST /classes` - Create new class

### Role-Based Endpoints
- `GET /students` - Get students (teachers see all, parents see their children)
- `GET /teachers` - Get all teachers
- `GET /classes` - Get all classes

### Messaging Endpoints
- `POST /messages` - Send a message
- `GET /messages` - Get messages for current user

## Default Users

### Teacher (Admin Privileges)
- **Username**: teacher
- **Email**: teacher@classmate.app
- **Password**: teacher123
- **Role**: teacher
- **Class**: 1A

### Sample Parent
- **Username**: parent1
- **Email**: parent1@example.com
- **Password**: parent123
- **Role**: parent

### Sample Student
- **Username**: student1
- **Email**: student1@example.com
- **Password**: student123
- **Role**: student
- **Grade**: 1st

## Development

### Database Management

```bash
# Reset database (drops and recreates all tables)
python recreate_tables.py

# Create new admin user
python create_admin.py
```

### Environment Management

```bash
# Update environment.yml after adding new packages
conda env export --no-builds > environment.yml

# Update existing environment
conda env update -f environment.yml
```

## Project Structure

```
classmate_app/
├── app.py              # Main FastAPI application
├── database.py         # Database configuration
├── models.py           # SQLAlchemy models
├── schemas.py          # Pydantic schemas
├── auth.py             # Authentication logic
├── create_db.py        # Database initialization
├── create_admin.py     # Admin user creation
├── recreate_tables.py  # Database reset utility
├── requirements.txt    # Pip dependencies
├── environment.yml     # Conda environment
└── README.md           # This file
