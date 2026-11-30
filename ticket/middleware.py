from django.conf import settings
from django.shortcuts import redirect

EXEMPT_PATH_PREFIXES = [
    '/accounts/login/',
    '/accounts/signup/',
    '/accounts/logout/',
    '/captcha/',
    '/static/',
    '/media/',
    '/admin/',
]


class LoginRequiredMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.user.is_authenticated:
            is_exempt = any(request.path.startswith(prefix) for prefix in EXEMPT_PATH_PREFIXES)
            if not is_exempt:
                return redirect(settings.LOGIN_URL)

        return self.get_response(request)
