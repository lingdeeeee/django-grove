"""Grove 项目总路由。"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('flora.urls')),
    path('favicon.ico', RedirectView.as_view(url='/static/images/logo.svg', permanent=True)),
]

# 开发环境下由 Django 直接托管 MEDIA_ROOT 中的实物照片（DEBUG=False 时交给 Web 服务器）
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
