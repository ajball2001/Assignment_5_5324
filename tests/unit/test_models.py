import unittest
from datetime import datetime, timedelta
from app.models import User, Task, Category


class TestUserModel(unittest.TestCase):

    def setUp(self):
        self.user = User(1, 'alice', 'alice@example.com')

    def test_user_id_stored(self):
        self.assertEqual(self.user.id, 1)

    def test_user_username_stored(self):
        self.assertEqual(self.user.username, 'alice')

    def test_user_email_stored(self):
        self.assertEqual(self.user.email, 'alice@example.com')

    def test_password_hashing(self):
        self.user.set_password('password123')
        self.assertNotEqual(self.user.password_hash, 'password123')
        self.assertTrue(self.user.check_password('password123'))
        self.assertFalse(self.user.check_password('wrongpassword'))

    def test_check_password_correct(self):
        self.user.set_password('SecurePass123!')
        self.assertTrue(self.user.check_password('SecurePass123!'))

    def test_check_password_wrong(self):
        self.user.set_password('SecurePass123!')
        self.assertFalse(self.user.check_password('Wrong!'))

    def test_to_dict_does_not_expose_password(self):
        self.user.set_password('secret')
        d = self.user.to_dict()
        self.assertNotIn('password_hash', d)

    def test_to_dict_has_id(self):
        d = self.user.to_dict()
        self.assertEqual(d['id'], 1)

    def test_to_dict_has_username(self):
        d = self.user.to_dict()
        self.assertEqual(d['username'], 'alice')

    def test_to_dict_has_email(self):
        d = self.user.to_dict()
        self.assertEqual(d['email'], 'alice@example.com')


class TestTaskModel(unittest.TestCase):

    def test_task_default_status_is_todo(self):
        task = Task(1, 'Test Task')
        self.assertEqual(task.status, 'todo')

    def test_task_default_priority_is_medium(self):
        task = Task(1, 'Test Task')
        self.assertEqual(task.priority, 'medium')

    def test_task_status_transition_todo_to_in_progress(self):
        task = Task(1, 'Test', status='todo')
        task.update_status('in_progress')
        self.assertEqual(task.status, 'in_progress')

    def test_task_status_transition_in_progress_to_completed(self):
        task = Task(1, 'Test', status='in_progress')
        task.update_status('completed')
        self.assertEqual(task.status, 'completed')

    def test_task_status_transitions_full_chain(self):
        task = Task(1, 'Test', status='todo')
        task.update_status('in_progress')
        self.assertEqual(task.status, 'in_progress')
        task.update_status('completed')
        self.assertEqual(task.status, 'completed')

    def test_invalid_status_transition_back_to_todo(self):
        task = Task(1, 'Test', status='completed')
        with self.assertRaises(ValueError):
            task.update_status('todo')

    def test_invalid_status_skip_todo_to_completed(self):
        task = Task(1, 'Test', status='todo')
        with self.assertRaises(ValueError):
            task.update_status('completed')

    def test_invalid_status_name_raises(self):
        task = Task(1, 'Test', status='todo')
        with self.assertRaises(ValueError):
            task.update_status('unknown_status')

    def test_task_due_date_past_raises(self):
        past = datetime.utcnow() - timedelta(days=1)
        task = Task(1, 'Test', due_date=past)
        with self.assertRaises(ValueError):
            task.validate_due_date()

    def test_task_due_date_future_ok(self):
        future = datetime.utcnow() + timedelta(days=1)
        task = Task(1, 'Test', due_date=future)
        task.validate_due_date()  # should not raise

    def test_assign_to_user_changes_user_id(self):
        task = Task(1, 'Test', user_id=1)
        task.assign_to_user(2)
        self.assertEqual(task.user_id, 2)

    def test_task_to_dict_contains_all_fields(self):
        task = Task(5, 'Do work', user_id=1, priority='high', category_id=3)
        d = task.to_dict()
        self.assertEqual(d['id'], 5)
        self.assertEqual(d['title'], 'Do work')
        self.assertEqual(d['user_id'], 1)
        self.assertEqual(d['status'], 'todo')
        self.assertEqual(d['priority'], 'high')
        self.assertEqual(d['category_id'], 3)
        self.assertIsNone(d['due_date'])


class TestCategoryModel(unittest.TestCase):

    def test_category_stores_id_and_name(self):
        c = Category(1, 'Work')
        self.assertEqual(c.id, 1)
        self.assertEqual(c.name, 'Work')

    def test_to_dict_values(self):
        d = Category(3, 'Errands').to_dict()
        self.assertEqual(d['id'], 3)
        self.assertEqual(d['name'], 'Errands')

    def test_to_dict_has_id_key(self):
        d = Category(1, 'Personal').to_dict()
        self.assertIn('id', d)

    def test_to_dict_has_name_key(self):
        d = Category(1, 'Personal').to_dict()
        self.assertIn('name', d)

    def test_category_multiple_instances_independent(self):
        c1 = Category(1, 'Work')
        c2 = Category(2, 'Personal')
        self.assertNotEqual(c1.id, c2.id)
        self.assertNotEqual(c1.name, c2.name)

    def test_category_to_dict_no_extra_fields(self):
        d = Category(1, 'Work').to_dict()
        self.assertEqual(set(d.keys()), {'id', 'name'})

    def test_category_id_can_be_any_int(self):
        c = Category(999, 'Big ID')
        self.assertEqual(c.id, 999)


if __name__ == '__main__':
    unittest.main()
