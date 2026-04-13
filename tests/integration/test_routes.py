import json
import unittest
from app import create_app
from app.store import store


def _register(client, username, email, password='SecurePass123!'):
    return client.post('/api/auth/register', json={
        'username': username,
        'email': email,
        'password': password,
    })


def _login(client, username, password='SecurePass123!'):
    resp = client.post('/api/auth/login', json={
        'username': username,
        'password': password,
    })
    return json.loads(resp.data)['token']


def _auth(token):
    return {'Authorization': f'Bearer {token}'}


class TestIntegrationRoutes(unittest.TestCase):

    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()
        store.reset()

    # Scenario 1: Register then login
    def test_scenario_1_register_then_login(self):
        resp = _register(self.client, 'alice', 'alice@example.com')
        self.assertEqual(resp.status_code, 201)
        data = json.loads(resp.data)
        self.assertIn('token', data)

        token = _login(self.client, 'alice')
        resp = self.client.get('/api/users/me', headers=_auth(token))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(json.loads(resp.data)['username'], 'alice')

    # Scenario 2: Create task (authenticated) - verifies persistence
    def test_scenario_2_create_and_retrieve_task(self):
        _register(self.client, 'bob', 'bob@example.com')
        token = _login(self.client, 'bob')

        resp = self.client.post('/api/tasks/', json={'title': 'Write tests', 'priority': 'high'},
                                headers=_auth(token))
        self.assertEqual(resp.status_code, 201)
        task_data = json.loads(resp.data)
        self.assertIn('id', task_data)
        self.assertEqual(task_data['status'], 'todo')

        task_id = task_data['id']
        get_resp = self.client.get(f'/api/tasks/{task_id}', headers=_auth(token))
        self.assertEqual(get_resp.status_code, 200)
        self.assertEqual(json.loads(get_resp.data)['title'], 'Write tests')

    # Scenario 3: Create task (unauthenticated) - 401
    def test_scenario_3_create_task_unauthenticated(self):
        resp = self.client.post('/api/tasks/', json={'title': 'No auth'})
        self.assertEqual(resp.status_code, 401)
        self.assertEqual(len(store.tasks), 0)

    # Scenario 4: Update task - title change persisted
    def test_scenario_4_update_task_title(self):
        _register(self.client, 'carol', 'carol@example.com')
        token = _login(self.client, 'carol')

        task_id = json.loads(
            self.client.post('/api/tasks/', json={'title': 'Old Title'},
                             headers=_auth(token)).data)['id']

        self.client.put(f'/api/tasks/{task_id}', json={'title': 'New Title'},
                        headers=_auth(token))

        resp = self.client.get(f'/api/tasks/{task_id}', headers=_auth(token))
        self.assertEqual(json.loads(resp.data)['title'], 'New Title')

    # Scenario 5: Delete task - subsequent GET returns 404
    def test_scenario_5_delete_task(self):
        _register(self.client, 'dan', 'dan@example.com')
        token = _login(self.client, 'dan')

        task_id = json.loads(
            self.client.post('/api/tasks/', json={'title': 'Delete me'},
                             headers=_auth(token)).data)['id']

        del_resp = self.client.delete(f'/api/tasks/{task_id}', headers=_auth(token))
        self.assertEqual(del_resp.status_code, 200)

        get_resp = self.client.get(f'/api/tasks/{task_id}', headers=_auth(token))
        self.assertEqual(get_resp.status_code, 404)

    # Scenario 6: Filter tasks by status
    def test_scenario_6_filter_tasks_by_status(self):
        _register(self.client, 'eve', 'eve@example.com')
        token = _login(self.client, 'eve')

        self.client.post('/api/tasks/', json={'title': 'Todo 1'}, headers=_auth(token))
        self.client.post('/api/tasks/', json={'title': 'Todo 2'}, headers=_auth(token))

        resp = self.client.get('/api/tasks/?status=todo', headers=_auth(token))
        tasks = json.loads(resp.data)
        self.assertEqual(len(tasks), 2)
        for t in tasks:
            self.assertEqual(t['status'], 'todo')

    # Scenario 7: Assign task to user
    def test_scenario_7_assign_task_to_user(self):
        _register(self.client, 'grace', 'grace@example.com')
        _register(self.client, 'henry', 'henry@example.com')
        token_g = _login(self.client, 'grace')
        token_h = _login(self.client, 'henry')

        henry_id = json.loads(
            self.client.get('/api/users/me', headers=_auth(token_h)).data)['id']
        task_id = json.loads(
            self.client.post('/api/tasks/', json={'title': 'Assign me'},
                             headers=_auth(token_g)).data)['id']

        resp = self.client.patch(f'/api/tasks/{task_id}/assign',
                                 json={'assignee_id': henry_id},
                                 headers=_auth(token_g))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(json.loads(resp.data)['user_id'], henry_id)

    # Scenario 8: Cross-user task access denied
    def test_scenario_8_cross_user_access_denied(self):
        _register(self.client, 'ian', 'ian@example.com')
        _register(self.client, 'jen', 'jen@example.com')
        token_i = _login(self.client, 'ian')
        token_j = _login(self.client, 'jen')

        task_id = json.loads(
            self.client.post('/api/tasks/', json={'title': 'Ians task'},
                             headers=_auth(token_i)).data)['id']

        resp_get = self.client.get(f'/api/tasks/{task_id}', headers=_auth(token_j))
        self.assertIn(resp_get.status_code, (403, 404))

        resp_del = self.client.delete(f'/api/tasks/{task_id}', headers=_auth(token_j))
        self.assertIn(resp_del.status_code, (403, 404))

    # Scenario 9: Token refresh flow
    def test_scenario_9_token_refresh(self):
        _register(self.client, 'kim', 'kim@example.com')
        old_token = _login(self.client, 'kim')

        resp = self.client.post('/api/auth/refresh', headers=_auth(old_token))
        self.assertEqual(resp.status_code, 200)
        new_token = json.loads(resp.data)['token']
        self.assertIsNotNone(new_token)

        resp2 = self.client.get('/api/users/me', headers=_auth(new_token))
        self.assertEqual(resp2.status_code, 200)
        self.assertEqual(json.loads(resp2.data)['username'], 'kim')

    # Scenario 10: Category-task relationship
    def test_scenario_10_category_task_relationship(self):
        _register(self.client, 'leo', 'leo@example.com')
        token = _login(self.client, 'leo')

        cat_id = json.loads(
            self.client.post('/api/categories/', json={'name': 'Work'},
                             headers=_auth(token)).data)['id']

        self.client.post('/api/tasks/',
                         json={'title': 'Work task', 'category_id': cat_id},
                         headers=_auth(token))
        self.client.post('/api/tasks/', json={'title': 'Personal task'},
                         headers=_auth(token))

        resp = self.client.get(f'/api/tasks/?category_id={cat_id}',
                               headers=_auth(token))
        tasks = json.loads(resp.data)
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]['category_id'], cat_id)


if __name__ == '__main__':
    unittest.main()
