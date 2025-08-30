from rest_framework import viewsets, permissions, decorators, response, status
from django.contrib.auth.models import User
from .models import Post, Comment, Profile
from .serializers import PostSerializer, CommentSerializer, ProfileSerializer

class IsOwnerOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        # owner-only for write ops
        if isinstance(obj, Post) or isinstance(obj, Comment):
            return obj.user == request.user
        if isinstance(obj, Profile):
            return obj.user == request.user
        return False

class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.select_related('user').all()
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]

    def perform_create(self, serializer):
        # Só usuários autenticados chegam aqui por causa do IsAuthenticatedOrReadOnly
        serializer.save(user=self.request.user)

    @decorators.action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def like(self, request, pk=None):
        post = self.get_object()
        post.likes.add(request.user)
        return response.Response({'status': 'liked'})

    @decorators.action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def unlike(self, request, pk=None):
        post = self.get_object()
        post.likes.remove(request.user)
        return response.Response({'status': 'unliked'})

class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.select_related('user', 'post').all()
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class ProfileViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Profile.objects.select_related('user').all()
    serializer_class = ProfileSerializer
    permission_classes = [permissions.AllowAny]

    @decorators.action(detail=True, methods=['get'])
    def followers(self, request, pk=None):
        profile = self.get_object()
        users = [p.user.username for p in profile.followers.all()]
        return response.Response(users)

    @decorators.action(detail=True, methods=['get'])
    def following(self, request, pk=None):
        profile = self.get_object()
        users = [p.user.username for p in profile.follows.all()]
        return response.Response(users)

    @decorators.action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def follow(self, request, pk=None):
        target = self.get_object()
        request.user.profile.follows.add(target)
        return response.Response({'status': 'followed'}, status=status.HTTP_200_OK)

    @decorators.action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def unfollow(self, request, pk=None):
        target = self.get_object()
        request.user.profile.follows.remove(target)
        return response.Response({'status': 'unfollowed'}, status=status.HTTP_200_OK)
