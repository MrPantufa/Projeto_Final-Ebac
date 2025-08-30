from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import Post

@login_required
def explore(request):
    # exclui o próprio usuário da lista de exploráveis
    users = User.objects.exclude(id=request.user.id)
    return render(request, "user/explore.html", {"users": users})
