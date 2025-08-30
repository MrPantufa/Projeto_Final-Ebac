
# --- NEW: Explore users ---
from django.db.models import Count
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render

@login_required
def explore(request):
    qs = User.objects.annotate(
        posts_count=Count('posts')
    ).order_by('-date_joined')
    users = qs.exclude(id=request.user.id)
    following_profiles = set(request.user.profile.follows.values_list('user__id', flat=True))
    return render(request, 'user/explore.html', {
        'users': users,
        'following_ids': following_profiles,
    })
