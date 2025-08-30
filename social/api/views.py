
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from rest_framework import viewsets, permissions, decorators, response, status
from ..models import Profile, Post, Comment
from .serializers import PostSerializer, CommentSerializer, ProfileSerializer, UserPublicSerializer

class IsOwnerOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        user = request.user
        if isinstance(obj, Post):
            return obj.user == user
        if isinstance(obj, Comment):
            return obj.user == user
        if isinstance(obj, Profile):
            return obj.user == user
        return False

class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.select_related('user').prefetch_related('likes', 'comments__user')
    serializer_class = PostSerializer
    permission_classes = [IsOwnerOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @decorators.action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def like(self, request, pk=None):
        post = self.get_object()
        post.likes.add(request.user)
        return response.Response({'status': 'liked', 'likes_count': post.likes.count()})

    @decorators.action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def unlike(self, request, pk=None):
        post = self.get_object()
        post.likes.remove(request.user)
        return response.Response({'status': 'unliked', 'likes_count': post.likes.count()})

class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.select_related('user', 'post')
    serializer_class = CommentSerializer
    permission_classes = [IsOwnerOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class ProfileViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Profile.objects.select_related('user')
    serializer_class = ProfileSerializer
    permission_classes = [permissions.AllowAny]

    @decorators.action(detail=True, methods=['get'])
    def followers(self, request, pk=None):
        profile = self.get_object()
        users = [f.user for f in profile.followers.all()]
        data = UserPublicSerializer(users, many=True).data
        return response.Response({'count': len(data), 'results': data})

    @decorators.action(detail=True, methods=['get'])
    def following(self, request, pk=None):
        profile = self.get_object()
        users = [f.user for f in profile.follows.all()]
        data = UserPublicSerializer(users, many=True).data
        return response.Response({'count': len(data), 'results': data})

    @decorators.action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def follow(self, request, pk=None):
        target = self.get_object()
        request.user.profile.follows.add(target)
        return response.Response({'status': 'following'}, status=status.HTTP_200_OK)

    @decorators.action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def unfollow(self, request, pk=None):
        target = self.get_object()
        request.user.profile.follows.remove(target)
        return response.Response({'status': 'not_following'}, status=status.HTTP_200_OK)
