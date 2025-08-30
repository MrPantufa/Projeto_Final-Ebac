# -*- coding: utf-8 -*-
from django.urls import path

from .api_profile_me import profile_me
from .profile_settings_view import settings_profile

urlpatterns = [
    path("settings/profile/", settings_profile, name="settings_profile__patch"),
    path("api/profiles/me/", profile_me),
    path("api/profile/me/",  profile_me),
    path("api/profile/",     profile_me),
    path("api/users/me/",    profile_me),
]
