from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('api-auth/', include('rest_framework.urls')),
    path('admin/', admin.site.urls),

    
    path('', include('social.urls_avatar_patch')),

    
    path('', include('social.urls')),
    path('api/', include('social.api_urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
