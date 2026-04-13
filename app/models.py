from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

VALID_STATUSES = ('todo', 'in_progress', 'completed')
VALID_TRANSITIONS = {
    'todo': ('in_progress',),
    'in_progress': ('completed',),
    'completed': (),
}


class User:
    def __init__(self, id, username, email):
        self.id = id
        self.username = username
        self.email = email
        self.password_hash = None

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        if not self.password_hash:
            return False
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
        }


class Task:
    def __init__(self, id, title, user_id=None, status='todo',
                 priority='medium', due_date=None, category_id=None):
        self.id = id
        self.title = title
        self.user_id = user_id
        self.status = status
        self.priority = priority
        self.due_date = due_date
        self.category_id = category_id

    def update_status(self, new_status):
        if new_status not in VALID_STATUSES:
            raise ValueError(f'Invalid status: {new_status}')
        allowed = VALID_TRANSITIONS.get(self.status, ())
        if new_status not in allowed:
            raise ValueError(
                f"Cannot transition from '{self.status}' to '{new_status}'"
            )
        self.status = new_status

    def validate_due_date(self):
        if self.due_date and self.due_date < datetime.utcnow():
            raise ValueError('Due date cannot be in the past')

    def assign_to_user(self, user_id):
        self.user_id = user_id

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'user_id': self.user_id,
            'status': self.status,
            'priority': self.priority,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'category_id': self.category_id,
        }


class Category:
    def __init__(self, id, name):
        self.id = id
        self.name = name

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
        }
