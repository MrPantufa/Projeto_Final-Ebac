PATCH v11 — Avatar & /api/profiles/me/
=====================================

Arquivos incluídos
------------------
social/utils_avatar.py
social/api_profile_me.py
social/profile_settings_view.py
social/urls_avatar_patch.py
templates/settings_profile.html

Como integrar
-------------
1) Copie a pasta 'social' deste patch para o seu app 'social' (apenas os quatro arquivos novos).
   Copie o arquivo 'templates/settings_profile.html' para a sua pasta 'templates/' do projeto.

2) Habilite DRF e parsers (se ainda não tiver) no settings.py:
   INSTALLED_APPS += ["rest_framework"]
   MEDIA_URL = "/media/"
   # MEDIA_ROOT deve apontar para a sua pasta 'media'

   REST_FRAMEWORK = {
       "DEFAULT_AUTHENTICATION_CLASSES": [
           "rest_framework.authentication.SessionAuthentication",
           "rest_framework.authentication.BasicAuthentication",
       ],
       "DEFAULT_PARSER_CLASSES": [
           "rest_framework.parsers.JSONParser",
           "rest_framework.parsers.FormParser",
           "rest_framework.parsers.MultiPartParser",
       ],
   }

3) Adicione as urls no seu urls principal (ex.: core/urls.py):
   from django.urls import path, include
   from django.conf import settings
   from django.conf.urls.static import static

   urlpatterns = [
       # ...suas urls...
       path("", include("social.urls_avatar_patch")),
   ] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

4) Garanta que o modelo Profile tenha campo avatar (ImageField) e display_name (CharField opcional).
   Exemplo:
       class Profile(models.Model):
           user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
           display_name = models.CharField(max_length=120, blank=True)
           avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)

   Depois rode:
       pip install Pillow djangorestframework
       python manage.py makemigrations
       python manage.py migrate

Endpoints resultantes
---------------------
- HTML:  GET/POST /settings/profile/   (aceita multipart; campos de arquivo: avatar, photo, image, profile_picture, picture, profile_pic, avatar_file, file)
- API :  GET/PATCH/POST/PUT /api/profiles/me/  (e aliases /api/profile/me/, /api/profile/, /api/users/me/)
