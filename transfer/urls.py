from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('captcha/', include('captcha.urls')),
                  path('admin/', admin.site.urls),
                  path('accounts/', include('accounts.urls'), name='accounts'),
                  path('tracking/', include('tracking.urls'), name='tracking'),
                  path('ticket/', include('ticket.urls'), name='ticket'),
              ] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT) + static(settings.MEDIA_URL,
                                                                                           document_root=settings.MEDIA_ROOT)
