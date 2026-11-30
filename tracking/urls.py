from django.urls import path

from . import views

app_name = 'tracking'

urlpatterns = [
    path('request/', views.request, name='request'),
    path("send/request/", views.send_request, name="send_request"),
    path('driver/request/', views.driver_request, name='driver_request'),
    path("accept/driver/<int:travel_id>", views.accept_travel, name="accept_travel"),
    path('travel/<int:travel_id>', views.travel, name='travel'),
    path("travel/<int:travel_id>/change-status/", views.change_travel_status, name="change_travel_status"),
    path("geocode/", views.geocode, name="geocode"),
    path('get_route/', views.get_route, name='get_route'),
    path('report/', views.report, name='report'),
]
