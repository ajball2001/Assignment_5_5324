import unittest
from unittest.mock import MagicMock
from app.services.task_service import TaskService
from app.services.notification_service import NotificationService
from app.store import store


class TestTaskService(unittest.TestCase):

    def setUp(self):
        store.reset()
        self.mock_notif = MagicMock(spec=NotificationService)
        self.task_service = TaskService(notification_service=self.mock_notif)
        self.user_id = 1

    def test_create_task_returns_task(self):
        task = self.task_service.create_task(self.user_id, {'title': 'My Task'})
        self.assertIsNotNone(task)
        self.assertEqual(task.title, 'My Task')

    def test_create_task_defaults_to_todo(self):
        task = self.task_service.create_task(self.user_id, {'title': 'My Task'})
        self.assertEqual(task.status, 'todo')

    def test_create_task_sets_priority(self):
        task = self.task_service.create_task(self.user_id, {'title': 'T', 'priority': 'high'})
        self.assertEqual(task.priority, 'high')

    def test_create_task_with_category(self):
        task = self.task_service.create_task(self.user_id, {'title': 'T', 'category_id': 5})
        self.assertEqual(task.category_id, 5)

    def test_get_task_returns_correct(self):
        task = self.task_service.create_task(self.user_id, {'title': 'Find me'})
        found = self.task_service.get_task(task.id, self.user_id)
        self.assertEqual(found.id, task.id)
        self.assertEqual(found.title, 'Find me')

    def test_get_task_wrong_user_returns_none(self):
        task = self.task_service.create_task(self.user_id, {'title': 'Private'})
        result = self.task_service.get_task(task.id, 999)
        self.assertIsNone(result)

    def test_get_task_nonexistent_returns_none(self):
        result = self.task_service.get_task(9999, self.user_id)
        self.assertIsNone(result)

    def test_get_user_tasks_returns_all(self):
        self.task_service.create_task(self.user_id, {'title': 'T1'})
        self.task_service.create_task(self.user_id, {'title': 'T2'})
        tasks = self.task_service.get_user_tasks(self.user_id)
        self.assertEqual(len(tasks), 2)

    def test_get_user_tasks_filters_by_priority(self):
        self.task_service.create_task(self.user_id, {'title': 'High', 'priority': 'high'})
        self.task_service.create_task(self.user_id, {'title': 'Low', 'priority': 'low'})
        tasks = self.task_service.get_user_tasks(self.user_id, {'priority': 'high'})
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0].priority, 'high')

    def test_get_user_tasks_filters_by_status(self):
        t1 = self.task_service.create_task(self.user_id, {'title': 'T1'})
        t1.update_status('in_progress')
        self.task_service.create_task(self.user_id, {'title': 'T2'})
        tasks = self.task_service.get_user_tasks(self.user_id, {'status': 'todo'})
        self.assertEqual(len(tasks), 1)

    def test_update_task_title(self):
        task = self.task_service.create_task(self.user_id, {'title': 'Original'})
        updated = self.task_service.update_task(task.id, self.user_id, {'title': 'Updated'})
        self.assertEqual(updated.title, 'Updated')

    def test_delete_task_removes_it(self):
        task = self.task_service.create_task(self.user_id, {'title': 'Delete me'})
        result = self.task_service.delete_task(task.id, self.user_id)
        self.assertTrue(result)
        self.assertIsNone(self.task_service.get_task(task.id, self.user_id))

    def test_delete_task_wrong_user_returns_false(self):
        task = self.task_service.create_task(self.user_id, {'title': 'Mine'})
        result = self.task_service.delete_task(task.id, 999)
        self.assertFalse(result)

    def test_complete_task_sends_notification(self):
        task = self.task_service.create_task(self.user_id, {'title': 'Test Task'})
        task.update_status('in_progress')
        self.task_service.complete_task(task.id, self.user_id)
        self.mock_notif.send_completion_email.assert_called_once()

    def test_complete_task_updates_status(self):
        task = self.task_service.create_task(self.user_id, {'title': 'T'})
        task.update_status('in_progress')
        result, error = self.task_service.complete_task(task.id, self.user_id)
        self.assertIsNone(error)
        self.assertEqual(result.status, 'completed')

    def test_complete_task_invalid_transition_returns_error(self):
        task = self.task_service.create_task(self.user_id, {'title': 'T'})
        result, error = self.task_service.complete_task(task.id, self.user_id)
        self.assertIsNone(result)
        self.assertIsNotNone(error)

    def test_assign_task_changes_user_id(self):
        task = self.task_service.create_task(self.user_id, {'title': 'Assign me'})
        result = self.task_service.assign_task(task.id, self.user_id, 2)
        self.assertEqual(result.user_id, 2)

    def test_complete_task_not_found_returns_error(self):
        result, error = self.task_service.complete_task(9999, self.user_id)
        self.assertIsNone(result)
        self.assertEqual(error, 'Task not found')


class TestAuthService(unittest.TestCase):

    def setUp(self):
        from app import create_app
        store.reset()
        self.app = create_app()
        self.ctx = self.app.app_context()
        self.ctx.push()
        from app.services.auth_service import AuthService
        self.auth_service = AuthService(store)

    def tearDown(self):
        self.ctx.pop()

    def test_register_creates_user_in_store(self):
        self.auth_service.register('bob', 'bob@example.com', 'SecurePass1!')
        user = store.get_user_by_username('bob')
        self.assertIsNotNone(user)
        self.assertEqual(user.username, 'bob')

    def test_register_returns_user_id_and_token(self):
        result = self.auth_service.register('bob', 'bob@example.com', 'SecurePass1!')
        self.assertIn('user_id', result)
        self.assertIn('token', result)

    def test_login_correct_credentials_returns_token(self):
        self.auth_service.register('carol', 'carol@example.com', 'SecurePass1!')
        result = self.auth_service.login('carol', 'SecurePass1!')
        self.assertIsNotNone(result)
        self.assertIn('token', result)

    def test_login_wrong_password_returns_none(self):
        self.auth_service.register('dave', 'dave@example.com', 'SecurePass1!')
        result = self.auth_service.login('dave', 'WrongPass1!')
        self.assertIsNone(result)

    def test_login_nonexistent_user_returns_none(self):
        result = self.auth_service.login('nobody', 'AnyPass1!')
        self.assertIsNone(result)

    def test_refresh_token_returns_token(self):
        result = self.auth_service.refresh_token(1)
        self.assertIn('token', result)
        self.assertIsNotNone(result['token'])


if __name__ == '__main__':
    unittest.main()
