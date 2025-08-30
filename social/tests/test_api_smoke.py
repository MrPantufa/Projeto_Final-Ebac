from django.test import TestCase
from django.contrib.auth.models import User
from social.models import Post

class ApiSmokeTests(TestCase):
    def setUp(self):
        self.u1 = User.objects.create_user(username="apiuser", password="Senha@123")

    def test_api_posts_list_anonimo_ok(self):
        resp = self.client.get("/api/posts/")
        self.assertIn(resp.status_code, [200, 401, 403])

    def test_api_posts_create_requer_auth(self):
        resp = self.client.post("/api/posts/", data={"content": "anon nao pode"})
        self.assertIn(resp.status_code, [401, 403])

        self.client.login(username="apiuser", password="Senha@123")
        resp = self.client.post("/api/posts/", data={"content": "post api"})
        self.assertIn(resp.status_code, [200, 201])
        self.assertTrue(Post.objects.filter(user=self.u1, content="post api").exists())
