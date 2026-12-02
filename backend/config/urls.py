from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.views.static import serve
from django.views.static import serve
from django.conf import settings
from django.urls import re_path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('houses.urls')),    
    path('', include('requests.urls')), 
    
]
handler404 = 'django.views.defaults.page_not_found'

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Раздача фронтенда
urlpatterns += [
    # 1. Сначала явно говорим: если запрос на главную "/", отдай файл "index.html"
    path('', serve, {'document_root': settings.FRONTEND_DIR, 'path': 'index.html'}),
    path('', include('users.urls')),
    # 2. Все остальные файлы (css, js, картинки, page/catalog.html) отдаем по пути
    re_path(r'^(?P<path>.*)$', serve, {'document_root': settings.FRONTEND_DIR}),
]