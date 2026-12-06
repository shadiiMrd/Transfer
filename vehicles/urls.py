from django.urls import path
from . import views
app_name = 'vehicles'

urlpatterns = [
path('add/' , views.add_car, name='add_car'),
]