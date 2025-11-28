from django.urls import path
from . import views

app_name = "users_auth"

urlpatterns = [
    path('', views.login_view, name="login_root"),   # root URL serves login
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
]
