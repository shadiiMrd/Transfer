from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('signup/', views.SignUpView.as_view(), name='signup'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('login/', views.logIn, name='login'),
    path('logout/', views.logOut, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('edit/profile/', views.editProfile, name='editProfile'),
    path('edit/remove/profileimg/', views.remove_profile_img, name='remove_profile_img'),
    path('car/info/', views.car_info, name='car_info'),
    path('car/info/add/', views.add_car_info, name='add_car_info'),
    path('car/info/edit/<int:car_id>', views.car_info_edit, name='car_info_edit'),
]
