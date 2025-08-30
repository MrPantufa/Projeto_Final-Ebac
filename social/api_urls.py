from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import PostViewSet, CommentViewSet, ProfileViewSet

router = DefaultRouter()
router.register('posts', PostViewSet, basename='post')
router.register('comments', CommentViewSet, basename='comment')
router.register('profiles', ProfileViewSet, basename='profile')

urlpatterns = [
    path('', include(router.urls)),
]
