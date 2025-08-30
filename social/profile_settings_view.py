# -*- coding: utf-8 -*-
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.contrib import messages

try:
    from social.models import Profile
except Exception:
    Profile = None

from .utils_avatar import ALLOWED_FILE_FIELDS  # type: ignore


@login_required
def settings_profile(request):
    """/settings/profile/ resiliente para upload de avatar + display_name.
    Mantém compatibilidade com form tradicional e chamadas multipart automatizadas.
    """
    if Profile is None:
        messages.error(request, "Profile model não encontrado (social.models.Profile)." )
        return redirect("/")

    p, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        if "display_name" in request.POST:
            p.display_name = (request.POST.get("display_name") or "").strip()

        file_obj = None
        for k in ALLOWED_FILE_FIELDS:
            if k in request.FILES:
                file_obj = request.FILES[k]
                break
        if file_obj is not None:
            try:
                p.avatar = file_obj
            except Exception:
                # caso o modelo ainda não tenha avatar, ignora silenciosamente
                pass

        p.save()
        messages.success(request, "Perfil atualizado com sucesso.")
        return redirect("/settings/profile/")

    return render(request, "settings_profile.html", {"profile": p})
