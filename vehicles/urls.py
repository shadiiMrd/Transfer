from django.urls import path
from . import views

app_name = 'vehicles'

urlpatterns = [
    path('car/add/', views.car_add, name='car-add'),
    path('car/info/', views.car_info, name='car_info'),
    path('car/edit/', views.car_edit, name='car_edit'),
]
