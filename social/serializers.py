from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Post, Comment, Profile

class UserMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username')

class ProfileSerializer(serializers.ModelSerializer):
    user = UserMiniSerializer(read_only=True)
    followers_count = serializers.IntegerField(source='followers.count', read_only=True)
    following_count = serializers.IntegerField(source='follows.count', read_only=True)

    class Meta:
        model = Profile
        fields = ('id', 'user', 'display_name', 'location', 'bio', 'avatar', 'cover',
                  'followers_count', 'following_count')

class CommentSerializer(serializers.ModelSerializer):
    user = UserMiniSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ('id', 'user', 'post', 'content', 'created_at')
        read_only_fields = ('user', 'created_at')

class PostSerializer(serializers.ModelSerializer):
    user = UserMiniSerializer(read_only=True)
    likes_count = serializers.IntegerField(source='likes.count', read_only=True)

    class Meta:
        model = Post
        fields = ('id', 'user', 'content', 'created_at', 'likes_count')
        read_only_fields = ('user', 'created_at')
