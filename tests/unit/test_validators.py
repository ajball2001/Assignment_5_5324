import unittest
from unittest.mock import MagicMock
from app.utils.validators import (
    validate_email,
    validate_password_strength,
    validate_task_data,
    sanitize_input,
)
from app.services.notification_service import NotificationService


class TestValidateEmail(unittest.TestCase):

    def test_valid_email_basic(self):
        self.assertTrue(validate_email('user@example.com'))

    def test_valid_email_subdomain(self):
        self.assertTrue(validate_email('test.user@domain.co.uk'))

    def test_valid_email_with_plus_tag(self):
        self.assertTrue(validate_email('user+tag@example.com'))

    def test_valid_email_with_dots(self):
        self.assertTrue(validate_email('first.last@example.org'))

    def test_invalid_email_no_at(self):
        self.assertFalse(validate_email('invalidemail.com'))

    def test_invalid_email_starts_with_at(self):
        self.assertFalse(validate_email('@example.com'))

    def test_invalid_email_no_domain(self):
        self.assertFalse(validate_email('user@'))

    def test_invalid_email_plain_string(self):
        self.assertFalse(validate_email('invalid'))

    def test_valid_email_formats_batch(self):
        valid = ['user@example.com', 'test.user@domain.co.uk', 'user+tag@example.com']
        for email in valid:
            self.assertTrue(validate_email(email), f'Expected True for {email}')

    def test_invalid_email_formats_batch(self):
        invalid = ['@example.com', 'user@', 'invalid']
        for email in invalid:
            self.assertFalse(validate_email(email), f'Expected False for {email}')


class TestValidatePasswordStrength(unittest.TestCase):

    def test_password_too_short(self):
        self.assertFalse(validate_password_strength('short'))

    def test_password_no_uppercase(self):
        self.assertFalse(validate_password_strength('nouppercase123!'))

    def test_password_no_numbers(self):
        self.assertFalse(validate_password_strength('NoNumbers!'))

    def test_valid_password(self):
        self.assertTrue(validate_password_strength('SecurePass123!'))

    def test_password_exactly_8_chars_valid(self):
        self.assertTrue(validate_password_strength('Abcdef1!'))

    def test_password_7_chars_invalid(self):
        self.assertFalse(validate_password_strength('Abcd1!x'))

    def test_password_strength_requirements_batch(self):
        weak = ['short', 'nouppercase1!', 'NoNumbers!']
        for p in weak:
            self.assertFalse(validate_password_strength(p), f'Expected False for {p}')


class TestValidateTaskData(unittest.TestCase):

    def test_valid_task_data(self):
        valid, error = validate_task_data({'title': 'Do something'})
        self.assertTrue(valid)
        self.assertIsNone(error)

    def test_invalid_task_data_missing_title(self):
        valid, error = validate_task_data({'priority': 'high'})
        self.assertFalse(valid)
        self.assertIsNotNone(error)

    def test_invalid_task_data_empty_title(self):
        valid, error = validate_task_data({'title': '   '})
        self.assertFalse(valid)

    def test_invalid_task_data_none(self):
        valid, error = validate_task_data(None)
        self.assertFalse(valid)


class TestSanitizeInput(unittest.TestCase):

    def test_sanitize_removes_script_tag(self):
        clean = sanitize_input('<script>alert("xss")</script>')
        self.assertNotIn('<script>', clean)

    def test_sanitize_removes_html_tags(self):
        clean = sanitize_input('Hello <b>World</b>')
        self.assertNotIn('<b>', clean)
        self.assertIn('Hello', clean)
        self.assertIn('World', clean)

    def test_sanitize_clean_text_unchanged(self):
        text = 'Just plain text here'
        self.assertEqual(sanitize_input(text), text)

    def test_sanitize_xss_payload(self):
        clean = sanitize_input('Hello <script>alert(\'xss\')</script>')
        self.assertNotIn('<script>', clean)

    def test_sanitize_multiple_tags(self):
        clean = sanitize_input('<h1>Title</h1><p>Body</p>')
        self.assertNotIn('<h1>', clean)
        self.assertNotIn('<p>', clean)


class TestNotificationService(unittest.TestCase):

    def test_send_completion_email_callable(self):
        ns = NotificationService()
        task = MagicMock()
        ns.send_completion_email(task)  # should not raise

    def test_send_due_date_reminder_callable(self):
        ns = NotificationService()
        task = MagicMock()
        ns.send_due_date_reminder(task)  # should not raise


class TestTokenRequired(unittest.TestCase):

    def setUp(self):
        from app import create_app
        from app.store import store
        self.app = create_app()
        store.reset()

    def test_token_required_no_token_returns_401(self):
        with self.app.test_client() as client:
            resp = client.get('/api/tasks/')
            self.assertEqual(resp.status_code, 401)

    def test_token_required_invalid_token_returns_401(self):
        with self.app.test_client() as client:
            resp = client.get('/api/tasks/',
                              headers={'Authorization': 'Bearer badtoken'})
            self.assertEqual(resp.status_code, 401)

    def test_token_required_missing_bearer_prefix_returns_401(self):
        with self.app.test_client() as client:
            resp = client.get('/api/tasks/',
                              headers={'Authorization': 'sometoken'})
            self.assertEqual(resp.status_code, 401)


if __name__ == '__main__':
    unittest.main()
