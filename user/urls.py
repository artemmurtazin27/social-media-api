from django.urls import path

from user.views import CreateUserView, CreateTokenView, LogoutView

app_name = 'user'

urlpatterns = [
    path("register/", CreateUserView.as_view(), name="create_user"),
    path("login/", CreateTokenView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
]