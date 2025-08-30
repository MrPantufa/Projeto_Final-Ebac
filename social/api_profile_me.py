# -*- coding: utf-8 -*-
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import JSONParser, FormParser, MultiPartParser
from rest_framework.response import Response

try:
    from social.models import Profile  # seu app 'social' com Profile(user, display_name, avatar?)
except Exception:  # pragma: no cover
    Profile = None

from .utils_avatar import ALLOWED_FILE_FIELDS  # type: ignore


def _build_abs(request, url_or_none):
    if not url_or_none:
        return None
    try:
        return request.build_absolute_uri(url_or_none)
    except Exception:
        return url_or_none


@api_view(["GET", "PATCH", "POST", "PUT"])
@permission_classes([IsAuthenticated])
@parser_classes([JSONParser, FormParser, MultiPartParser])
def profile_me(request):
    """Endpoint resiliente em /api/profiles/me/ (e aliases).
    - GET  => dados do perfil
    - PATCH/POST/PUT => atualiza display_name e/ou avatar via multipart/form-data
    Aceita vários nomes de campo para o arquivo (avatar, photo, image, profile_picture, ...).
    """
    if Profile is None:
        return Response({"detail": "Profile model not found in social.models"}, status=500)

    p, _ = Profile.objects.get_or_create(user=request.user)

    if request.method in ("PATCH", "POST", "PUT"):
        # display_name é opcional
        if "display_name" in request.data:
            p.display_name = (request.data.get("display_name") or "").strip()

        # arquivo (qualquer dos aliases esperados)
        file_obj = None
        for k in ALLOWED_FILE_FIELDS:
            if k in request.FILES:
                file_obj = request.FILES[k]
                break
        if file_obj is not None:
            try:
                p.avatar = file_obj  # requer ImageField no modelo
            except Exception:
                # se o projeto ainda não tiver campo avatar, não quebra o resto
                pass

        p.save()

    data = {
        "id": p.id,
        "user": {"id": request.user.id, "username": request.user.username},
        "display_name": getattr(p, "display_name", ""),
        "avatar": _build_abs(request, getattr(getattr(p, "avatar", None), "url", None)),
    }
    return Response(data)
