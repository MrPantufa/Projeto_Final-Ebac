
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='auth/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('password/change/', auth_views.PasswordChangeView.as_view(template_name='auth/password_change.html'), name='password_change'),
    path('password/change/done/', auth_views.PasswordChangeDoneView.as_view(template_name='auth/password_change_done.html'), name='password_change_done'),

    path('profile/<str:username>/', views.profile_detail, name='profile_detail'),
    path('profile/<str:username>/follow/', views.toggle_follow, name='toggle_follow'),
    path('settings/profile/', views.profile_edit, name='profile_edit'),

    path('profile/<str:username>/followers/', views.follow_list, {'mode': 'followers'}, name='followers_list'),
    path('profile/<str:username>/following/', views.follow_list, {'mode': 'following'}, name='following_list'),

    # NOVO: explorar
    path('explore/', views.explore, name='explore'),

    path('post/create/', views.post_create, name='post_create'),
    path('post/<int:pk>/like/', views.toggle_like, name='toggle_like'),
    path('post/<int:pk>/comment/', views.comment_create, name='comment_create'),
    path('comment/<int:pk>/delete/', views.comment_delete, name='comment_delete'),
]
