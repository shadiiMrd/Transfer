import captcha
from django.contrib.auth.decorators import login_not_required
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from captcha import views as captcha_views

for view in (
        captcha_views.captcha_image,
        captcha_views.captcha_audio,
        captcha_views.captcha_refresh
):
    login_not_required(view)

urlpatterns = [
                  path('captcha/', include('captcha.urls')),
                  path('admin/', admin.site.urls),
                  path('accounts/', include('accounts.urls'), name='accounts'),
                  path('tracking/', include('tracking.urls'), name='tracking'),
                  path('vehicles/', include('vehicles.urls'), name='vehicles'),
                  path('ticket/', include('ticket.urls'), name='ticket'),
              ] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT) + static(settings.MEDIA_URL,
                                                                                           document_root=settings.MEDIA_ROOT)
