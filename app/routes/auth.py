from flask import Blueprint, request, jsonify
from app.store import store
from app.services.auth_service import AuthService
from app.utils.validators import validate_email, validate_password_strength
from app.utils.decorators import token_required

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')
_auth_service = AuthService(store)


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')

    if not username or not email or not password:
        return jsonify({'error': 'Missing required fields'}), 400
    if not validate_email(email):
        return jsonify({'error': 'Invalid email format'}), 400
    if not validate_password_strength(password):
        return jsonify({'error': 'Password does not meet strength requirements'}), 400
    if store.get_user_by_username(username):
        return jsonify({'error': 'Username already taken'}), 400

    result = _auth_service.register(username, email, password)
    return jsonify(result), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    username = data.get('username', '')
    password = data.get('password', '')

    result = _auth_service.login(username, password)
    if not result:
        return jsonify({'error': 'Invalid credentials'}), 401
    return jsonify(result), 200


@auth_bp.route('/refresh', methods=['POST'])
@token_required
def refresh(current_user):
    result = _auth_service.refresh_token(current_user.id)
    return jsonify(result), 200
