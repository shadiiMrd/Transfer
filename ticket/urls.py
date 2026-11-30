from django.urls import path

from . import views

app_name = 'ticket'

urlpatterns = [
    path('list/', views.ticket_list, name='ticket_list'),
    path('detail/<int:ticket_id>/', views.ticket_detail, name='ticket_detail'),
    path('add/', views.ticket_add, name='ticket_add'),
    path('reply/<int:ticket_id>/', views.ticket_reply, name='ticket_reply'),
    path('status/change/<int:ticket_id>/', views.ticket_status, name='change_status'),
]
