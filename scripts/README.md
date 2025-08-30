# Scripts Directory

This directory contains all debugging, testing, and setup scripts for the Classmate App project, organized for easy reuse and maintenance.

## Directory Structure

```
scripts/
├── debug/          # Debugging tools and utilities
├── setup/          # Database and initial setup scripts
├── tests/          # Testing scripts and utilities
└── README.md       # This file
```

## Setup Scripts (`scripts/setup/`)

### Database Setup
- **`create_tables.py`** - Creates all database tables from scratch
- **`recreate_tables.py`** - Drops and recreates all database tables (destructive)
- **`create_admin.py`** - Creates an admin user account

#### Usage:
```bash
# Create database tables
python scripts/setup/create_tables.py

# Recreate all tables (WARNING: destroys existing data)
python scripts/setup/recreate_tables.py

# Create admin user
python scripts/setup/create_admin.py
```

## Testing Scripts (`scripts/tests/`)

### Authentication Tests
- **`test_bcrypt.py`** - Tests password hashing functionality
- **`test_login_fix.py`** - Tests login functionality and fixes
- **`test_registration_debug.py`** - Debug registration process
- **`test_registration_isolated.py`** - Isolated registration testing

### Database Tests
- **`test_db_simple.py`** - Simple database connection and query tests

#### Usage:
```bash
# Test password hashing
python scripts/tests/test_bcrypt.py

# Test login functionality
python scripts/tests/test_login_fix.py

# Test registration process
python scripts/tests/test_registration_debug.py

# Test database connection
python scripts/tests/test_db_simple.py
```

## Debug Scripts (`scripts/debug/`)

### Legacy Files (for reference)
- **`auth.py`** - Legacy authentication module
- **`database.py`** - Legacy database configuration
- **`models.py`** - Legacy data models
- **`schemas.py`** - Legacy data schemas

### Chat Testing
- **`chat_client.html`** - HTML client for testing WebSocket chat functionality

#### Usage:
```bash
# Open chat client in browser for testing
open scripts/debug/chat_client.html
```

## Running Scripts

### Prerequisites
Make sure you have the virtual environment activated and dependencies installed:

```bash
# Activate conda environment
conda activate classmate_app

# Or activate virtual environment
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

### Environment Variables
Ensure your `.env` file is properly configured with database credentials:

```env
DATABASE_URL=postgresql://username:password@localhost/classmate_app
SECRET_KEY=your-secret-key
```

### Common Workflows

#### 1. Fresh Database Setup
```bash
# Create tables
python scripts/setup/create_tables.py

# Create admin user
python scripts/setup/create_admin.py

# Test database connection
python scripts/tests/test_db_simple.py
```

#### 2. Testing Authentication
```bash
# Test password hashing
python scripts/tests/test_bcrypt.py

# Test registration
python scripts/tests/test_registration_debug.py

# Test login
python scripts/tests/test_login_fix.py
```

#### 3. Database Reset (Development Only)
```bash
# WARNING: This will destroy all data
python scripts/setup/recreate_tables.py

# Recreate admin user
python scripts/setup/create_admin.py
```

#### 4. Chat System Testing
```bash
# Start the server
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Open chat client in browser
open scripts/debug/chat_client.html
```

## Script Descriptions

### Setup Scripts

#### `create_tables.py`
Creates all database tables based on SQLAlchemy models. Safe to run multiple times (won't recreate existing tables).

**Features:**
- Creates users, messages, classes tables
- Sets up proper relationships and constraints
- Handles existing table detection

#### `recreate_tables.py`
**⚠️ DESTRUCTIVE OPERATION** - Drops all existing tables and recreates them.

**Use cases:**
- Development environment reset
- Schema changes that require table recreation
- Clean slate testing

#### `create_admin.py`
Creates an administrative user account with elevated privileges.

**Default credentials:**
- Username: admin
- Email: admin@classmate.com
- Password: admin123 (change in production!)

### Testing Scripts

#### `test_bcrypt.py`
Tests the password hashing and verification system.

**Tests:**
- Password hashing functionality
- Password verification
- Hash consistency
- Security parameters

#### `test_login_fix.py`
Comprehensive login system testing.

**Tests:**
- User authentication
- Password verification
- Session management
- Error handling

#### `test_registration_debug.py`
Debug and test user registration process.

**Tests:**
- User creation
- Validation rules
- Duplicate handling
- Database persistence

#### `test_db_simple.py`
Basic database connectivity and functionality tests.

**Tests:**
- Database connection
- Basic CRUD operations
- Table existence
- Query execution

### Debug Scripts

#### `chat_client.html`
Standalone HTML client for testing WebSocket chat functionality.

**Features:**
- WebSocket connection testing
- Message sending/receiving
- Connection status display
- User presence simulation
- Typing indicators

**Usage:**
1. Start the FastAPI server
2. Open the HTML file in a web browser
3. Enter user IDs and test chat functionality

## Troubleshooting

### Common Issues

#### Database Connection Errors
```bash
# Check database is running
pg_ctl status

# Test connection
python scripts/tests/test_db_simple.py
```

#### Import Errors
```bash
# Make sure you're in the project root
cd /path/to/classmate_app

# Check Python path
python -c "import sys; print(sys.path)"

# Run with module syntax if needed
python -m scripts.tests.test_db_simple
```

#### Permission Errors
```bash
# Make scripts executable
chmod +x scripts/setup/*.py
chmod +x scripts/tests/*.py
```

### Environment Issues

#### Virtual Environment Not Activated
```bash
# Check current environment
which python

# Should show path to your virtual environment
# If not, activate it:
conda activate classmate_app
```

#### Missing Dependencies
```bash
# Install all requirements
pip install -r requirements.txt

# Or install specific packages
pip install fastapi uvicorn sqlalchemy psycopg2-binary
```

## Best Practices

### Before Running Scripts
1. Always backup your database before running destructive operations
2. Test scripts in development environment first
3. Check environment variables are set correctly
4. Ensure virtual environment is activated

### Script Development
1. Add proper error handling and logging
2. Include usage examples in docstrings
3. Make scripts idempotent when possible
4. Add appropriate exit codes for automation

### Testing
1. Run tests before deploying changes
2. Keep test data separate from production data
3. Clean up test artifacts after running
4. Document expected test outcomes

## Contributing

When adding new scripts:

1. Place them in the appropriate directory (`setup/`, `tests/`, or `debug/`)
2. Add proper documentation and usage examples
3. Update this README with script descriptions
4. Include error handling and logging
5. Test scripts in clean environment before committing

## Security Notes

- Never commit sensitive credentials to version control
- Use environment variables for configuration
- Rotate default passwords in production
- Limit script permissions in production environments
- Review scripts for security vulnerabilities before deployment
