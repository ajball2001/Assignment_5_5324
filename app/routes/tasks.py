from flask import Blueprint, request, jsonify
from app.store import store
from app.services.task_service import TaskService
from app.utils.validators import validate_task_data
from app.utils.decorators import token_required

tasks_bp = Blueprint('tasks', __name__, url_prefix='/api/tasks')
_task_service = TaskService()


@tasks_bp.route('/', methods=['GET'])
@token_required
def get_tasks(current_user):
    filters = {}
    if request.args.get('status'):
        filters['status'] = request.args.get('status')
    if request.args.get('priority'):
        filters['priority'] = request.args.get('priority')
    if request.args.get('category_id'):
        try:
            filters['category_id'] = int(request.args.get('category_id'))
        except ValueError:
            return jsonify({'error': 'Invalid category_id'}), 400
    tasks = _task_service.get_user_tasks(current_user.id, filters)
    return jsonify([t.to_dict() for t in tasks]), 200


@tasks_bp.route('/', methods=['POST'])
@token_required
def create_task(current_user):
    data = request.get_json() or {}
    valid, error = validate_task_data(data)
    if not valid:
        return jsonify({'error': error}), 400
    task = _task_service.create_task(current_user.id, data)
    return jsonify(task.to_dict()), 201


@tasks_bp.route('/<int:task_id>', methods=['GET'])
@token_required
def get_task(current_user, task_id):
    task = _task_service.get_task(task_id, current_user.id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    return jsonify(task.to_dict()), 200


@tasks_bp.route('/<int:task_id>', methods=['PUT'])
@token_required
def update_task(current_user, task_id):
    data = request.get_json() or {}
    try:
        task = _task_service.update_task(task_id, current_user.id, data)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    return jsonify(task.to_dict()), 200


@tasks_bp.route('/<int:task_id>', methods=['DELETE'])
@token_required
def delete_task(current_user, task_id):
    success = _task_service.delete_task(task_id, current_user.id)
    if not success:
        return jsonify({'error': 'Task not found'}), 404
    return jsonify({'message': 'Task deleted'}), 200


@tasks_bp.route('/<int:task_id>/complete', methods=['PATCH'])
@token_required
def complete_task(current_user, task_id):
    task, error = _task_service.complete_task(task_id, current_user.id)
    if error == 'Task not found':
        return jsonify({'error': error}), 404
    if error:
        return jsonify({'error': error}), 400
    return jsonify(task.to_dict()), 200


@tasks_bp.route('/<int:task_id>/assign', methods=['PATCH'])
@token_required
def assign_task(current_user, task_id):
    data = request.get_json() or {}
    assignee_id = data.get('assignee_id')
    if not assignee_id:
        return jsonify({'error': 'assignee_id is required'}), 400
    assignee = store.get_user_by_id(assignee_id)
    if not assignee:
        return jsonify({'error': 'Assignee not found'}), 404
    task = _task_service.assign_task(task_id, current_user.id, assignee_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    return jsonify(task.to_dict()), 200
