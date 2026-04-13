import jwt
from datetime import datetime, timedelta

_DEFAULT_SECRET = 'dev-secret-key'


class AuthService:
    def __init__(self, store):
        self.store = store

    def _secret(self):
        try:
            from flask import current_app
            return current_app.config['SECRET_KEY']
        except RuntimeError:
            return _DEFAULT_SECRET

    def register(self, username, email, password):
        from app.models import User
        user = User(self.store.next_user_id(), username, email)
        user.set_password(password)
        self.store.add_user(user)
        token = self._generate_token(user.id)
        return {'user_id': user.id, 'token': token}

    def login(self, username, password):
        user = self.store.get_user_by_username(username)
        if not user or not user.check_password(password):
            return None
        return {'token': self._generate_token(user.id)}

    def refresh_token(self, user_id):
        return {'token': self._generate_token(user_id)}

    def _generate_token(self, user_id):
        payload = {
            'user_id': user_id,
            'exp': datetime.utcnow() + timedelta(hours=24),
        }
        return jwt.encode(payload, self._secret(), algorithm='HS256')
