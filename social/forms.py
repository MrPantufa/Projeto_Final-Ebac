from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile, Post, Comment

class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=False)
    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("display_name", "bio", "location", "avatar", "cover")
        widgets = {"bio": forms.Textarea(attrs={"rows": 3})}

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ("content",)

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ("content",)
