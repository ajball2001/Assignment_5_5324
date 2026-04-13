import re


def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_password_strength(password):
    if len(password) < 8:
        return False
    if not re.search(r'[A-Z]', password):
        return False
    if not re.search(r'[0-9]', password):
        return False
    return True


def validate_task_data(data):
    if not data or not data.get('title'):
        return False, 'Title is required'
    if not data['title'].strip():
        return False, 'Title cannot be blank'
    return True, None


def sanitize_input(text):
    return re.sub(r'<[^>]+>', '', text)
