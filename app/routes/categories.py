from flask import Blueprint, request, jsonify
from app.services.category_service import CategoryService
from app.utils.decorators import token_required

categories_bp = Blueprint('categories', __name__, url_prefix='/api/categories')
_category_service = CategoryService()


@categories_bp.route('/', methods=['GET'])
@token_required
def get_categories(current_user):
    categories = _category_service.get_all_categories()
    return jsonify([c.to_dict() for c in categories]), 200


@categories_bp.route('/', methods=['POST'])
@token_required
def create_category(current_user):
    data = request.get_json() or {}
    name = data.get('name', '').strip()
    if not name:
        return jsonify({'error': 'Name is required'}), 400
    category = _category_service.create_category(name)
    return jsonify(category.to_dict()), 201
