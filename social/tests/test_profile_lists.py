from django.test import TestCase, override_settings
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.conf import settings
import os, io
from PIL import Image

TEST_MEDIA = os.path.join(settings.BASE_DIR, "test_media")

def fake_image_bytes(format="PNG", size=(16,16), color=(255,0,0,0)):
    file = io.BytesIO()
    Image.new("RGBA", size, color).save(file, format)
    file.seek(0)
    return file.getvalue()

@override_settings(MEDIA_ROOT=TEST_MEDIA)
class ProfileAndListsTests(TestCase):
    def setUp(self):
        os.makedirs(TEST_MEDIA, exist_ok=True)
        self.u1 = User.objects.create_user(username="mateus", password="Senha@123")
        self.u2 = User.objects.create_user(username="carol", password="Senha@123")

    def login_as(self, user, password="Senha@123"):
        ok = self.client.login(username=user.username, password=password)
        self.assertTrue(ok)

    def test_editar_perfil_campos_opcionais_e_upload(self):
        self.login_as(self.u1)
        img = SimpleUploadedFile("avatar.png", fake_image_bytes(), content_type="image/png")
        cov = SimpleUploadedFile("cover.png", fake_image_bytes(size=(32,8)), content_type="image/png")

        # NÃO definir content_type manualmente — o TestClient cuida disso
        resp = self.client.post(
            reverse("profile_edit"),
            {
                "display_name": "Mateus Souza",
                "bio": "bio ok",
                "location": "BR",
                "avatar": img,
                "cover": cov,
            },
            follow=True
        )
        self.assertIn(resp.status_code, (200, 302))

        self.u1.refresh_from_db()
        self.u1.profile.refresh_from_db()
        self.assertTrue(self.u1.profile.avatar.name, "avatar deve ter sido salvo")
        self.assertTrue(self.u1.profile.cover.name, "cover deve ter sido salvo")

    def test_listas_de_seguidores_e_seguindo(self):
        self.login_as(self.u1)
        self.client.post(reverse("toggle_follow", kwargs={"username": "carol"}), follow=True)

        resp = self.client.get(reverse("followers_list", kwargs={"username": "carol"}))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "@mateus")

        resp = self.client.get(reverse("following_list", kwargs={"username": "mateus"}))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "@carol")
