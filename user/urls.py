from django.urls import path
from rest_framework.routers import DefaultRouter

from user.views import CreateUserView, CreateTokenView, LogoutView, ProfileViewSet

app_name = "user"

router = DefaultRouter()
router.register("profiles", ProfileViewSet, basename="profile")

urlpatterns = [
    path("register/", CreateUserView.as_view(), name="create_user"),
    path("login/", CreateTokenView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
] + router.urls
