from django.urls import path

from . import views

app_name = 'tracking'

urlpatterns = [
    path("request/", views.TravelCreateView.as_view(), name="request"),
    path("geocode/", views.geocode_search, name="geocode"),
    path("reverse/", views.reverse_geocode, name="reverse"),

]
