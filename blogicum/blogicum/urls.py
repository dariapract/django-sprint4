from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.staticfiles import views as static_views
from django.urls import include, path, re_path
from django.views.static import serve

from blog.views import RegisterView

urlpatterns = [
    path('admin/', admin.site.urls),
    path("auth/registration/", RegisterView.as_view(), name="registration"),
    path('auth/', include('django.contrib.auth.urls')),
    path('pages/', include('pages.urls')),
    path('', include('blog.urls')),
]

handler404 = 'pages.views.page_not_found'
handler500 = 'pages.views.server_failure'

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,
                          document_root=settings.MEDIA_ROOT)
else:
    urlpatterns += [
        re_path(r'^media/(?P<path>.*)$', serve,
                {'document_root': settings.MEDIA_ROOT}),
    ]

# Статика админки лежит внутри пакета Django, поэтому обычный serve с
# document_root её не найдёт. insecure=True заставляет искать через finders.
urlpatterns += [
    re_path(r'^static/(?P<path>.*)$', static_views.serve, {'insecure': True}),
]
