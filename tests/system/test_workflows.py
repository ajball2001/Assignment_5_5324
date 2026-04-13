import json
import unittest
from app import create_app
from app.store import store


class TestSystemWorkflows(unittest.TestCase):

    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()
        store.reset()

    def _register(self, username, email, password='SecurePass123!'):
        resp = self.client.post('/api/auth/register', json={
            'username': username,
            'email': email,
            'password': password,
        })
        return json.loads(resp.data)

    def _login(self, username, password='SecurePass123!'):
        resp = self.client.post('/api/auth/login', json={
            'username': username,
            'password': password,
        })
        return json.loads(resp.data)['token']

    def _auth(self, token):
        return {'Authorization': f'Bearer {token}'}

    # Workflow 1: Full Task Lifecycle
    def test_workflow_1_full_task_lifecycle(self):
        self._register('alice', 'alice@example.com')
        token = self._login('alice')

        # Create task
        resp = self.client.post('/api/tasks/', json={'title': 'Original Title'},
                                headers=self._auth(token))
        self.assertEqual(resp.status_code, 201)
        task = json.loads(resp.data)
        task_id = task['id']
        self.assertEqual(task['status'], 'todo')

        # Update title
        resp = self.client.put(f'/api/tasks/{task_id}',
                               json={'title': 'Updated Title'},
                               headers=self._auth(token))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(json.loads(resp.data)['title'], 'Updated Title')

        # Advance status: todo → in_progress
        resp = self.client.put(f'/api/tasks/{task_id}',
                               json={'status': 'in_progress'},
                               headers=self._auth(token))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(json.loads(resp.data)['status'], 'in_progress')

        # Complete task: in_progress → completed
        resp = self.client.patch(f'/api/tasks/{task_id}/complete',
                                 headers=self._auth(token))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(json.loads(resp.data)['status'], 'completed')

        # Delete task
        resp = self.client.delete(f'/api/tasks/{task_id}',
                                  headers=self._auth(token))
        self.assertEqual(resp.status_code, 200)

        # Verify gone
        resp = self.client.get(f'/api/tasks/{task_id}', headers=self._auth(token))
        self.assertEqual(resp.status_code, 404)

    # Workflow 2: Category Workflow
    def test_workflow_2_category_workflow(self):
        self._register('bob', 'bob@example.com')
        token = self._login('bob')

        # Create category
        resp = self.client.post('/api/categories/', json={'name': 'Work'},
                                headers=self._auth(token))
        self.assertEqual(resp.status_code, 201)
        cat_id = json.loads(resp.data)['id']

        # Create task in category
        resp = self.client.post('/api/tasks/',
                                json={'title': 'Work task', 'category_id': cat_id},
                                headers=self._auth(token))
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(json.loads(resp.data)['category_id'], cat_id)

        # Create task without category
        self.client.post('/api/tasks/', json={'title': 'Personal task'},
                         headers=self._auth(token))

        # Filter by category - only work task returned
        resp = self.client.get(f'/api/tasks/?category_id={cat_id}',
                               headers=self._auth(token))
        tasks = json.loads(resp.data)
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]['title'], 'Work task')
        self.assertEqual(tasks[0]['category_id'], cat_id)

        # Get all tasks - two total
        resp = self.client.get('/api/tasks/', headers=self._auth(token))
        all_tasks = json.loads(resp.data)
        self.assertEqual(len(all_tasks), 2)

        personal = [t for t in all_tasks if t['category_id'] is None]
        self.assertEqual(len(personal), 1)

    # Workflow 3: Error Recovery
    def test_workflow_3_error_recovery(self):
        self._register('carol', 'carol@example.com')
        self._register('dave', 'dave@example.com')
        token_c = self._login('carol')
        token_d = self._login('dave')

        # Bad auth - no token
        resp = self.client.get('/api/tasks/')
        self.assertEqual(resp.status_code, 401)

        # Invalid token
        resp = self.client.get('/api/tasks/',
                               headers={'Authorization': 'Bearer invalidtoken123'})
        self.assertEqual(resp.status_code, 401)

        # Create a valid task for carol
        resp = self.client.post('/api/tasks/', json={'title': 'Carol task'},
                                headers=self._auth(token_c))
        self.assertEqual(resp.status_code, 201)
        task_id = json.loads(resp.data)['id']

        # Cross-user access denied
        resp = self.client.get(f'/api/tasks/{task_id}', headers=self._auth(token_d))
        self.assertIn(resp.status_code, (403, 404))

        # Invalid status transition (todo → completed skips in_progress)
        resp = self.client.patch(f'/api/tasks/{task_id}/complete',
                                 headers=self._auth(token_c))
        self.assertEqual(resp.status_code, 400)

        # Validation error - missing title
        resp = self.client.post('/api/tasks/', json={'priority': 'high'},
                                headers=self._auth(token_c))
        self.assertEqual(resp.status_code, 400)

        # Duplicate registration
        resp = self.client.post('/api/auth/register', json={
            'username': 'carol',
            'email': 'carol2@example.com',
            'password': 'SecurePass123!',
        })
        self.assertEqual(resp.status_code, 400)

        # Original task still intact after all failed operations
        resp = self.client.get(f'/api/tasks/{task_id}', headers=self._auth(token_c))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(json.loads(resp.data)['title'], 'Carol task')

    # Workflow 4: Multi-user Isolation
    def test_workflow_4_multi_user_isolation(self):
        self._register('eve', 'eve@example.com')
        self._register('frank', 'frank@example.com')
        token_e = self._login('eve')
        token_f = self._login('frank')

        # Eve creates 3 tasks
        for i in range(3):
            resp = self.client.post('/api/tasks/', json={'title': f'Eve task {i+1}'},
                                    headers=self._auth(token_e))
            self.assertEqual(resp.status_code, 201)

        # Frank sees 0 tasks
        resp = self.client.get('/api/tasks/', headers=self._auth(token_f))
        frank_tasks = json.loads(resp.data)
        self.assertEqual(len(frank_tasks), 0)

        # Eve sees 3 tasks
        resp = self.client.get('/api/tasks/', headers=self._auth(token_e))
        eve_tasks = json.loads(resp.data)
        self.assertEqual(len(eve_tasks), 3)


if __name__ == '__main__':
    unittest.main()
