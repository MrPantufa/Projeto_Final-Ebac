
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import HttpResponseForbidden, HttpResponseRedirect
from django.urls import reverse
from .forms import SignUpForm, ProfileForm, PostForm, CommentForm
from .models import Profile, Post, Comment

def signup(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'auth/signup.html', {'form': form})

@login_required
def home(request):
    form = PostForm()
    following = request.user.profile.follows.all()
    posts = Post.objects.filter(user__profile__in=following).select_related('user').prefetch_related('likes', 'comments__user').distinct()
    return render(request, 'home.html', {'form': form, 'posts': posts})

@login_required
def post_create(request):
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user
            post.save()
            return redirect('home')
    return HttpResponseForbidden()

@login_required
def toggle_like(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.user in post.likes.all():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', reverse('home')))

@login_required
def comment_create(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            c = form.save(commit=False)
            c.user = request.user
            c.post = post
            c.save()
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', reverse('home')))

@login_required
def comment_delete(request, pk):
    comment = get_object_or_404(Comment, pk=pk, user=request.user)
    post_url = request.META.get('HTTP_REFERER', reverse('home'))
    comment.delete()
    return HttpResponseRedirect(post_url)

def profile_detail(request, username):
    user = get_object_or_404(User, username=username)
    posts = user.posts.all().prefetch_related('likes', 'comments__user')
    is_following = False
    if request.user.is_authenticated:
        is_following = user.profile in request.user.profile.follows.all()
    return render(request, 'profile/detail.html', {'profile_user': user, 'posts': posts, 'is_following': is_following})

@login_required
def toggle_follow(request, username):
    target = get_object_or_404(User, username=username)
    prof = request.user.profile
    if target.profile in prof.follows.all():
        prof.follows.remove(target.profile)
    else:
        if target != request.user:
            prof.follows.add(target.profile)
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', reverse('profile_detail', args=[username])))

@login_required
def profile_edit(request):
    prof = request.user.profile
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=prof)
        if form.is_valid():
            form.save()
            return redirect('profile_detail', username=request.user.username)
    else:
        form = ProfileForm(instance=prof)
    return render(request, 'profile/edit.html', {'form': form})

@login_required
def follow_list(request, username, mode):
    user = get_object_or_404(User, username=username)
    if mode == 'followers':
        profiles = user.profile.followers.all()
        title = 'Seguidores'
    else:
        profiles = user.profile.follows.all()
        title = 'Seguindo'
    users = [p.user for p in profiles]
    return render(request, 'profile/follow_list.html', {'profile_user': user, 'users': users, 'title': title})

@login_required
def explore(request):
    # Lista todos os usuários exceto o próprio, e marca quem já é seguido
    users = User.objects.exclude(id=request.user.id).select_related('profile').order_by('username')
    following_ids = set(request.user.profile.follows.values_list('user__id', flat=True))
    return render(request, 'user/explore.html', {'users': users, 'following_ids': following_ids})
