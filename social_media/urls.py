from rest_framework.routers import DefaultRouter
from social_media.views import PostViewSet


app_name = "social_media"

router = DefaultRouter()
router.register("posts", PostViewSet, basename="post")

urlpatterns = router.urls