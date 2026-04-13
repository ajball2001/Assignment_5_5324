# CSE 5324 – Assignment 5: Task Management API – Comprehensive Testing

A Flask-based Task Management REST API with a full testing suite covering unit, integration, and system tests.

## Project Structure

```
app/                        Application source code
  models.py                 User, Task, Category models
  store.py                  In-memory dict store
  utils/validators.py       Input validation utilities
  utils/decorators.py       token_required JWT decorator
  services/                 AuthService, TaskService, CategoryService, NotificationService
  routes/                   auth, tasks, categories, users blueprints
tests/
  unit/                     test_models.py, test_task_service.py, test_validators.py
  integration/              test_routes.py  (10 scenarios)
  system/                   test_workflows.py  (4 end-to-end workflows)
.github/workflows/tests.yml CI pipeline
.coveragerc                 Coverage configuration (fail_under = 85)
```

## Setup

```bash
pip install -r requirements.txt
```

## Running Tests

```bash
# All tests
python3 -m unittest tests/unit/test_models.py \
  tests/unit/test_task_service.py tests/unit/test_validators.py \
  tests/integration/test_routes.py tests/system/test_workflows.py -v

# With coverage
coverage run -m unittest tests/unit/test_models.py \
  tests/unit/test_task_service.py tests/unit/test_validators.py \
  tests/integration/test_routes.py tests/system/test_workflows.py
coverage report
coverage html   # generates htmlcov/index.html
```

## API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| /api/auth/register | POST | Register new user |
| /api/auth/login | POST | Authenticate, receive JWT |
| /api/auth/refresh | POST | Refresh token |
| /api/tasks/ | GET | List tasks (supports ?status=, ?priority=, ?category_id=) |
| /api/tasks/ | POST | Create task |
| /api/tasks/\<id\> | GET | Get task by ID |
| /api/tasks/\<id\> | PUT | Update task |
| /api/tasks/\<id\> | DELETE | Delete task |
| /api/tasks/\<id\>/complete | PATCH | Mark task completed |
| /api/tasks/\<id\>/assign | PATCH | Assign task to user |
| /api/categories/ | GET | List categories |
| /api/categories/ | POST | Create category |
| /api/users/me | GET | Current user profile |

## Test Summary

| Suite | File | Tests |
|---|---|---|
| Unit – Models | tests/unit/test_models.py | 22 |
| Unit – Services | tests/unit/test_task_service.py | 18 |
| Unit – Validators | tests/unit/test_validators.py | 20 |
| Integration | tests/integration/test_routes.py | 10 |
| System | tests/system/test_workflows.py | 4 |
| **Total** | | **74** |
