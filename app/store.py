class Store:
    def __init__(self):
        self.users = {}
        self.tasks = {}
        self.categories = {}
        self._user_counter = 0
        self._task_counter = 0
        self._category_counter = 0

    def reset(self):
        self.users.clear()
        self.tasks.clear()
        self.categories.clear()
        self._user_counter = 0
        self._task_counter = 0
        self._category_counter = 0

    def next_user_id(self):
        self._user_counter += 1
        return self._user_counter

    def next_task_id(self):
        self._task_counter += 1
        return self._task_counter

    def next_category_id(self):
        self._category_counter += 1
        return self._category_counter

    def add_user(self, user):
        self.users[user.id] = user

    def get_user_by_id(self, user_id):
        return self.users.get(user_id)

    def get_user_by_username(self, username):
        for user in self.users.values():
            if user.username == username:
                return user
        return None

    def add_task(self, task):
        self.tasks[task.id] = task

    def get_task(self, task_id):
        return self.tasks.get(task_id)

    def get_tasks_for_user(self, user_id, filters=None):
        tasks = [t for t in self.tasks.values() if t.user_id == user_id]
        if filters:
            if 'status' in filters:
                tasks = [t for t in tasks if t.status == filters['status']]
            if 'priority' in filters:
                tasks = [t for t in tasks if t.priority == filters['priority']]
            if 'category_id' in filters:
                tasks = [t for t in tasks if t.category_id == filters['category_id']]
        return tasks

    def update_task(self, task):
        self.tasks[task.id] = task

    def delete_task(self, task_id):
        self.tasks.pop(task_id, None)

    def add_category(self, category):
        self.categories[category.id] = category

    def get_all_categories(self):
        return list(self.categories.values())

    def get_category(self, category_id):
        return self.categories.get(category_id)


store = Store()
