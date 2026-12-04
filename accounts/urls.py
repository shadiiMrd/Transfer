from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('signup/', views.SignUpView.as_view(), name='signup'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('profile/', views.profile, name='profile'),
    path('edit/profile/', views.editProfile, name='editProfile'),
    path("password/change/", views.ChangePasswordView.as_view(), name="change_password"),
    path("password/reset/", views.CustomPasswordResetView.as_view(), name="password_reset"),
    path("password/reset/sent/", views.CustomPasswordResetDoneView.as_view(), name="password_reset_done"),
    path("password/reset/<uidb64>/<token>/", views.CustomPasswordResetConfirmView.as_view(),
         name="password_reset_confirm"),
    path("password/reset/complete/", views.CustomPasswordResetCompleteView.as_view(), name="password_reset_complete"),

    path('car/info/', views.car_info, name='car_info'),
    path('car/info/add/', views.add_car_info, name='add_car_info'),
    path('car/info/edit/<int:car_id>', views.car_info_edit, name='car_info_edit'),
]
