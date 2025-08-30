from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from social.models import Post, Comment
import re

class TwicloneTests(TestCase):
    def setUp(self):
        self.u1 = User.objects.create_user(username="mateus", password="Senha@123")
        self.u2 = User.objects.create_user(username="carol", password="Senha@123")
        self.u3 = User.objects.create_user(username="bob", password="Senha@123")

        self.p2 = Post.objects.create(user=self.u2, content="post da carol")
        self.p3 = Post.objects.create(user=self.u3, content="post do bob")

    def login_as(self, user, password="Senha@123"):
        ok = self.client.login(username=user.username, password=password)
        self.assertTrue(ok, f"falha ao logar como {user.username}")

    def test_signup_cria_usuario(self):
        resp = self.client.post(reverse("signup"), {
            "username": "novo_user",
            "email": "novo@teste.com",
            "password1": "Senha@123",
            "password2": "Senha@123",
        })
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(User.objects.filter(username="novo_user").exists())

    def test_login_invalido(self):
        resp = self.client.post(reverse("login"), {"username": "mateus", "password": "errada"})
        self.assertEqual(resp.status_code, 200)
        self.assertIn("form", resp.context)
        self.assertTrue(resp.context["form"].errors, "deveria haver erros no formulário de login")

    def test_paginas_restritas_exigem_login(self):
        for name, kwargs in [
            ("home", None),
            ("explore", None),
            ("profile_edit", None),
            ("toggle_follow", {"username": "carol"}),
            ("post_create", None),
            ("toggle_like", {"pk": self.p2.id}),
            ("comment_create", {"pk": self.p2.id}),
        ]:
            url = reverse(name, kwargs=kwargs) if kwargs else reverse(name)
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 302)

    def test_feed_mostra_apenas_seguidos(self):
        self.login_as(self.u1)
        resp = self.client.get(reverse("home"))
        self.assertNotContains(resp, "post da carol")
        self.assertNotContains(resp, "post do bob")

        self.client.post(reverse("toggle_follow", kwargs={"username": "carol"}))
        resp = self.client.get(reverse("home"))
        self.assertContains(resp, "post da carol")
        self.assertNotContains(resp, "post do bob")

        self.client.post(reverse("toggle_follow", kwargs={"username": "carol"}))
        resp = self.client.get(reverse("home"))
        self.assertNotContains(resp, "post da carol")

    def test_criar_post_e_aparecer_no_proprio_feed(self):
        self.login_as(self.u1)
        self.client.post(reverse("post_create"), {"content": "hello world"})
        self.assertTrue(Post.objects.filter(user=self.u1, content="hello world").exists())

    def test_like_toggle(self):
        self.login_as(self.u1)
        url = reverse("toggle_like", kwargs={"pk": self.p2.id})
        self.client.post(url)
        self.p2.refresh_from_db()
        self.assertIn(self.u1, self.p2.likes.all())
        self.client.post(url)
        self.p2.refresh_from_db()
        self.assertNotIn(self.u1, self.p2.likes.all())

    def test_comentar_e_excluir_apenas_do_proprio(self):
        self.login_as(self.u1)
        self.client.post(reverse("comment_create", kwargs={"pk": self.p2.id}), {"content": "oi carol"})
        c = Comment.objects.get(user=self.u1, post=self.p2)
        self.assertEqual(c.content, "oi carol")

        self.client.logout()
        self.login_as(self.u2)
        resp = self.client.post(reverse("comment_delete", kwargs={"pk": c.id}))
        self.assertEqual(resp.status_code, 404)

        self.client.logout()
        self.login_as(self.u1)
        resp = self.client.post(reverse("comment_delete", kwargs={"pk": c.id}))
        self.assertEqual(resp.status_code, 302)
        self.assertFalse(Comment.objects.filter(pk=c.id).exists())

    def test_explore_requer_login_e_nao_lista_si_mesmo(self):
        # sem login -> redirect
        resp = self.client.get(reverse("explore"))
        self.assertEqual(resp.status_code, 302)

        # logado -> a lista (<ul>...</ul>) não deve conter @mateus
        self.login_as(self.u1)
        resp = self.client.get(reverse("explore"))
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode("utf-8")

        # pega o primeiro bloco de <ul>...</ul> que é a listagem
        m = re.search(r"<ul>(.*?)</ul>", html, flags=re.S|re.I)
        self.assertIsNotNone(m, "não encontrou a lista <ul> de explore")
        lista_html = m.group(1)

        self.assertIn("@carol", lista_html)
        self.assertIn("@bob", lista_html)
        self.assertNotIn("@mateus", lista_html)
