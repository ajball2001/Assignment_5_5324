class TaskService:
    def __init__(self, store=None, notification_service=None):
        if store is None:
            from app.store import store as _store
            self._store = _store
        else:
            self._store = store
        self.notification_service = notification_service

    def create_task(self, user_id, data):
        from app.models import Task
        task = Task(
            id=self._store.next_task_id(),
            title=data['title'],
            user_id=user_id,
            priority=data.get('priority', 'medium'),
            category_id=data.get('category_id'),
        )
        self._store.add_task(task)
        return task

    def get_task(self, task_id, user_id):
        task = self._store.get_task(task_id)
        if not task or task.user_id != user_id:
            return None
        return task

    def get_user_tasks(self, user_id, filters=None):
        return self._store.get_tasks_for_user(user_id, filters)

    def update_task(self, task_id, user_id, data):
        task = self.get_task(task_id, user_id)
        if not task:
            return None
        if 'title' in data:
            task.title = data['title']
        if 'priority' in data:
            task.priority = data['priority']
        if 'status' in data:
            task.update_status(data['status'])
        if 'category_id' in data:
            task.category_id = data['category_id']
        self._store.update_task(task)
        return task

    def delete_task(self, task_id, user_id):
        task = self.get_task(task_id, user_id)
        if not task:
            return False
        self._store.delete_task(task_id)
        return True

    def complete_task(self, task_id, user_id):
        task = self.get_task(task_id, user_id)
        if not task:
            return None, 'Task not found'
        try:
            task.update_status('completed')
        except ValueError as e:
            return None, str(e)
        self._store.update_task(task)
        if self.notification_service:
            self.notification_service.send_completion_email(task)
        return task, None

    def assign_task(self, task_id, user_id, assignee_id):
        task = self.get_task(task_id, user_id)
        if not task:
            return None
        task.assign_to_user(assignee_id)
        self._store.update_task(task)
        return task
