# Quickstart Guide: Todo Backend API

**Feature**: Todo Backend API
**Last Updated**: 2026-02-08

## Overview

This guide will help you set up and run the Todo Backend API locally. The backend is a FastAPI application with SQLModel ORM, JWT authentication, and Neon PostgreSQL database.

## Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.11+** - [Download Python](https://www.python.org/downloads/)
- **pip** - Python package manager (included with Python)
- **Git** - Version control
- **Neon PostgreSQL Database** - Serverless PostgreSQL (already configured)
- **Text Editor/IDE** - VS Code, PyCharm, or similar

## Environment Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd <repository-name>
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

**Required packages** (from requirements.txt):
```
fastapi[all]>=0.109.0
sqlmodel>=0.0.14
asyncpg>=0.29.0
pyjwt>=2.8.0
python-dotenv>=1.0.0
uvicorn[standard]>=0.27.0
pytest>=7.4.0
pytest-asyncio>=0.21.0
httpx>=0.26.0
```

### 4. Configure Environment Variables

Create a `.env` file in the `backend/` directory:

```bash
# backend/.env
DATABASE_URL=postgresql://neondb_owner:npg_Yeoz7PfLO4BE@ep-lucky-sound-a7n9sd3x-pooler.ap-southeast-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require
BETTER_AUTH_SECRET=UyQ9YpA7KTKCILTbr2S2pa6UTqzVLm4H
BETTER_AUTH_URL=http://localhost:3000
ENVIRONMENT=development
```

**Important**: Never commit the `.env` file to version control. Add it to `.gitignore`.

### 5. Initialize Database

Run the database initialization script to create tables:

```bash
# From backend/ directory
python -c "from database import create_db_and_tables; import asyncio; asyncio.run(create_db_and_tables())"
```

Or create a simple init script:

```python
# backend/init_db.py
import asyncio
from database import create_db_and_tables

async def main():
    await create_db_and_tables()
    print("Database tables created successfully!")

if __name__ == "__main__":
    asyncio.run(main())
```

Run it:
```bash
python init_db.py
```

## Running the Server

### Development Mode

Start the server with auto-reload enabled:

```bash
# From backend/ directory
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API Base URL**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs (Swagger UI)
- **Alternative Docs**: http://localhost:8000/redoc (ReDoc)

### Production Mode

For production, use Gunicorn with Uvicorn workers:

```bash
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## Testing the API

### Using the Interactive Docs

1. Open http://localhost:8000/docs in your browser
2. Click "Authorize" button
3. Enter your JWT token: `Bearer <your-token>`
4. Try the endpoints interactively

### Using curl

**Get a JWT Token** (from frontend/Better Auth):
```bash
# You'll need to get this from the frontend after logging in
TOKEN="your-jwt-token-here"
```

**List Tasks**:
```bash
curl -X GET "http://localhost:8000/api/user123/tasks" \
  -H "Authorization: Bearer $TOKEN"
```

**Create Task**:
```bash
curl -X POST "http://localhost:8000/api/user123/tasks" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Buy groceries", "description": "Milk, eggs, bread"}'
```

**Get Single Task**:
```bash
curl -X GET "http://localhost:8000/api/user123/tasks/1" \
  -H "Authorization: Bearer $TOKEN"
```

**Update Task**:
```bash
curl -X PUT "http://localhost:8000/api/user123/tasks/1" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Buy groceries and cook dinner", "completed": true}'
```

**Toggle Completion**:
```bash
curl -X PATCH "http://localhost:8000/api/user123/tasks/1/complete" \
  -H "Authorization: Bearer $TOKEN"
```

**Delete Task**:
```bash
curl -X DELETE "http://localhost:8000/api/user123/tasks/1" \
  -H "Authorization: Bearer $TOKEN"
```

### Using Python httpx

```python
import httpx
import asyncio

async def test_api():
    token = "your-jwt-token-here"
    headers = {"Authorization": f"Bearer {token}"}

    async with httpx.AsyncClient(base_url="http://localhost:8000") as client:
        # List tasks
        response = await client.get("/api/user123/tasks", headers=headers)
        print("Tasks:", response.json())

        # Create task
        response = await client.post(
            "/api/user123/tasks",
            headers=headers,
            json={"title": "Test task", "description": "Testing API"}
        )
        print("Created:", response.json())

asyncio.run(test_api())
```

## Running Tests

### Run All Tests

```bash
# From backend/ directory
pytest
```

### Run Specific Test File

```bash
pytest tests/test_tasks.py
```

### Run with Coverage

```bash
pytest --cov=. --cov-report=html
```

View coverage report: `open htmlcov/index.html`

### Run Tests in Verbose Mode

```bash
pytest -v
```

## Project Structure

```
backend/
├── main.py              # FastAPI app entry point
├── config.py            # Environment configuration
├── database.py          # Database connection & session
├── models/
│   ├── __init__.py
│   └── task.py          # Task SQLModel
├── dependencies/
│   ├── __init__.py
│   └── auth.py          # JWT authentication
├── routes/
│   ├── __init__.py
│   └── tasks.py         # Task endpoints
├── schemas/
│   ├── __init__.py
│   └── error.py         # Error response models
├── tests/
│   ├── conftest.py      # Test fixtures
│   ├── test_auth.py     # Auth tests
│   ├── test_tasks.py    # Task endpoint tests
│   └── test_models.py   # Model validation tests
├── .env                 # Environment variables (not in git)
├── .env.example         # Environment template
├── requirements.txt     # Python dependencies
└── README.md            # Project documentation
```

## Common Issues & Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'fastapi'"

**Solution**: Make sure you've activated the virtual environment and installed dependencies:
```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### Issue: "Connection refused" when connecting to database

**Solution**:
1. Check that DATABASE_URL is correct in `.env`
2. Verify Neon database is accessible
3. Check SSL requirements: `?sslmode=require` in URL
4. Test connection: `psql $DATABASE_URL`

### Issue: "401 Unauthorized" on all requests

**Solution**:
1. Verify JWT token is valid and not expired
2. Check BETTER_AUTH_SECRET matches frontend secret
3. Ensure Authorization header format: `Bearer <token>`
4. Verify token contains "sub" claim with user_id

### Issue: "403 Forbidden" when accessing tasks

**Solution**:
1. Check that user_id in URL path matches user_id in JWT token
2. Verify JWT token is decoded correctly
3. Check logs for user_id mismatch errors

### Issue: "422 Validation Error" when creating tasks

**Solution**:
1. Ensure title is provided and 1-200 characters
2. Check description is max 1000 characters if provided
3. Verify JSON format is correct
4. Check Content-Type header is `application/json`

### Issue: CORS errors from frontend

**Solution**:
1. Verify BETTER_AUTH_URL in `.env` matches frontend URL
2. Check CORS middleware is configured in main.py
3. Ensure credentials are allowed in CORS config
4. Verify frontend sends correct Origin header

## Development Workflow

### 1. Make Code Changes

Edit files in `backend/` directory. The server will auto-reload if running with `--reload` flag.

### 2. Run Tests

```bash
pytest
```

### 3. Check Code Quality

```bash
# Format code
black .

# Check linting
flake8 .

# Type checking
mypy .
```

### 4. Update Database Schema

If you modify models:

**Development**:
```bash
# Drop and recreate tables
python init_db.py
```

**Production**:
```bash
# Create Alembic migration
alembic revision --autogenerate -m "Description of changes"

# Apply migration
alembic upgrade head
```

## Integration with Frontend

The frontend (Next.js) is already running at http://localhost:3000 (or 3002). To integrate:

### 1. Ensure Backend is Running

```bash
# Backend should be at http://localhost:8000
uvicorn main:app --reload
```

### 2. Update Frontend API Client

The frontend API client (`frontend/src/lib/api.ts`) should point to:
```typescript
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
```

### 3. Test End-to-End

1. Login on frontend (http://localhost:3000)
2. Frontend gets JWT token from Better Auth
3. Frontend sends requests to backend with token
4. Backend verifies token and returns user's tasks

### 4. Verify CORS

Check browser console for CORS errors. If present:
- Verify BETTER_AUTH_URL in backend `.env`
- Check CORS middleware configuration
- Ensure frontend origin is allowed

## Next Steps

After getting the backend running:

1. **Implement Remaining Features**: Follow the implementation plan in `plan.md`
2. **Write Tests**: Add tests for all endpoints in `tests/`
3. **Add Logging**: Implement structured logging for debugging
4. **Set Up CI/CD**: Configure automated testing and deployment
5. **Add Monitoring**: Set up error tracking and performance monitoring
6. **Production Deployment**: Deploy to cloud provider (AWS, GCP, Azure)

## Useful Commands

```bash
# Start server
uvicorn main:app --reload

# Run tests
pytest

# Run tests with coverage
pytest --cov

# Format code
black .

# Check types
mypy .

# Create database tables
python init_db.py

# Check database connection
python -c "from database import engine; print('Connected!' if engine else 'Failed')"

# View logs
tail -f logs/app.log

# Stop server
Ctrl+C
```

## Additional Resources

- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **SQLModel Documentation**: https://sqlmodel.tiangolo.com/
- **Neon Documentation**: https://neon.tech/docs
- **PyJWT Documentation**: https://pyjwt.readthedocs.io/
- **Pytest Documentation**: https://docs.pytest.org/

## Support

For issues or questions:
1. Check this quickstart guide
2. Review the implementation plan (`plan.md`)
3. Check the API specification (`spec.md`)
4. Review test examples in `tests/`
5. Open an issue in the repository

## Security Notes

**Important Security Considerations**:

1. **Never commit `.env` file** - Contains sensitive credentials
2. **Use HTTPS in production** - Encrypt data in transit
3. **Rotate secrets regularly** - Change BETTER_AUTH_SECRET periodically
4. **Validate all input** - Pydantic handles this automatically
5. **Log security events** - Monitor for suspicious activity
6. **Use rate limiting** - Prevent abuse (add in production)
7. **Keep dependencies updated** - Run `pip list --outdated` regularly

## License

[Your License Here]
