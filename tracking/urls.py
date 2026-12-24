from django.urls import path

from . import views

app_name = 'tracking'

urlpatterns = [
    path("", views.TravelCreateView.as_view(), name="request"),
    path("geocode/", views.geocode_search, name="geocode"),
    path("reverse/", views.reverse_geocode, name="reverse"),

    path('travel/acceptance/waiting/<int:travel_id>' , views.travel_acceptance_waiting , name='travel_acceptance_waiting'),
    path('travel/details/<int:travel_id>/', views.travel_detail, name="travel_detail"),
    path('travel/<int:travel_id>/start/', views.start_travel, name='start-travel'),
    path('travel/<int:travel_id>/end/', views.end_travel, name='end-travel'),
    path('travel/lists/' , views.travel_lists, name='travel_lists'),
    path('tarvel/canceled/<int:travel_id>/', views.canceled_travel, name='canceled_travel'),
    path('travel/rating/<int:travel_id>/', views.travel_rating, name='travel_rating'),

    path('travel/<int:travel_id>/location/', views.update_location, name='update-location'),
    path('travel/<int:travel_id>/location/latest/', views.travel_location, name='travel-location'),

    path('driver/requests/', views.driver_requests, name='driver-requests'),
    path('driver/requests/<int:travel_id>/accept/', views.accept_travel, name='accept-travel'),

]
