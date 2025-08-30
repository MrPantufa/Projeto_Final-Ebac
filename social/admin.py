from django.contrib import admin
from .models import Profile, Post, Comment

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'display_name', 'followers_count', 'following_count')
    search_fields = ('user__username', 'display_name')
    list_select_related = ('user',)

    def followers_count(self, obj):
        return obj.followers.count()
    followers_count.short_description = 'Seguidores'

    def following_count(self, obj):
        return obj.follows.count()
    following_count.short_description = 'Seguindo'

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'short_content', 'created_at', 'likes_count')
    search_fields = ('user__username', 'content')
    list_select_related = ('user',)
    date_hierarchy = 'created_at'

    def short_content(self, obj):
        return (obj.content[:50] + '...') if len(obj.content) > 50 else obj.content
    short_content.short_description = 'Conteúdo'

    def likes_count(self, obj):
        return obj.likes.count()
    likes_count.short_description = 'Curtidas'

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'post', 'created_at')
    search_fields = ('user__username', 'post__content', 'content')
    list_select_related = ('user', 'post')
    date_hierarchy = 'created_at'
