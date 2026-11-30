from django.urls import re_path
from .consumers import TravelConsumer

websocket_urlpatterns = [
    re_path(
        r"ws/travel/(?P<travel_id>\d+)/$",
        TravelConsumer.as_asgi(),
    ),
]