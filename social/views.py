from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import HttpResponseForbidden, HttpResponseRedirect, Http404
from django.urls import reverse
from .forms import SignUpForm, ProfileForm, PostForm, CommentForm
from .models import Profile, Post, Comment

def signup(request):
    if request.user.is_authenticated:
        return redirect("home")
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.get_or_create(user=user)
            login(request, user)
            return redirect("home")
    else:
        form = SignUpForm()
    return render(request, "auth/signup.html", {"form": form})

@login_required
def home(request):
    form = PostForm()
    following = request.user.profile.follows.all()
    posts = (Post.objects
             .filter(user__profile__in=following)
             .select_related("user")
             .prefetch_related("likes","comments__user")
             .distinct())
    return render(request, "home.html", {"form": form, "posts": posts})

@login_required
def post_create(request):
    if request.method == "POST":
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user
            post.save()
            return redirect("home")
    return HttpResponseForbidden()

@login_required
def toggle_like(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.user in post.likes.all():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)
    return HttpResponseRedirect(request.META.get("HTTP_REFERER", reverse("home")))

@login_required
def comment_create(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            c = form.save(commit=False)
            c.user = request.user
            c.post = post
            c.save()
    return HttpResponseRedirect(request.META.get("HTTP_REFERER", reverse("home")))

@login_required
def comment_delete(request, pk):
    try:
        comment = Comment.objects.get(pk=pk, user=request.user)
    except Comment.DoesNotExist:
        raise Http404
    post_url = request.META.get("HTTP_REFERER", reverse("home"))
    comment.delete()
    return HttpResponseRedirect(post_url)

def profile_detail(request, username):
    profile_user = get_object_or_404(User, username=username)
    posts = profile_user.posts.all().prefetch_related("likes","comments__user")
    is_following = False
    if request.user.is_authenticated:
        is_following = profile_user.profile in request.user.profile.follows.all()
    return render(request, "profile/detail.html", {"profile_user": profile_user, "posts": posts, "is_following": is_following})

@login_required
def toggle_follow(request, username):
    target = get_object_or_404(User, username=username)
    prof = request.user.profile
    if target.profile in prof.follows.all():
        prof.follows.remove(target.profile)
    else:
        if target != request.user:
            prof.follows.add(target.profile)
    return HttpResponseRedirect(request.META.get("HTTP_REFERER", reverse("profile_detail", args=[username])))

@login_required
def profile_edit(request):
    prof = request.user.profile
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=prof)
        if form.is_valid():
            obj = form.save(commit=False)
            if "avatar" in request.FILES:
                obj.avatar = request.FILES["avatar"]
            if "cover" in request.FILES:
                obj.cover = request.FILES["cover"]
            obj.save()
            return redirect("profile_detail", username=request.user.username)
    else:
        form = ProfileForm(instance=prof)
    return render(request, "profile/edit.html", {"form": form})

def follow_list(request, username, mode):
    """Lista 'Seguidores' ou 'Seguindo' para o usuário do perfil."""
    profile_user = get_object_or_404(User, username=username)
    if mode == "followers":
        profiles = profile_user.profile.followers.all()
        title = "Seguidores"
    else:
        profiles = profile_user.profile.follows.all()
        title = "Seguindo"
    users = [p.user for p in profiles]
    return render(request, "profile/follow_list.html", {"profile_user": profile_user, "users": users, "title": title})

@login_required
def explore(request):
    qs = User.objects.exclude(pk=request.user.pk).order_by("username")
    items = [{
        "username": u.username,
        "display_name": getattr(u.profile, "display_name", ""),
        "is_following": request.user.profile.follows.filter(pk=u.profile.pk).exists()
    } for u in qs]
    return render(request, "user/explore.html", {"items": items})
