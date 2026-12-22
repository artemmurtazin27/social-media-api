from django.urls import path
from rest_framework.routers import DefaultRouter
from social_media.views import PostViewSet, CommentViewSet

app_name = "social_media"

router = DefaultRouter()
router.register("posts", PostViewSet, basename="post")

comment_list = CommentViewSet.as_view(
    {"get": "list", "post": "create"}
)
comment_detail = CommentViewSet.as_view(
    {"get": "retrieve", "put": "update", "patch": "partial_update", "delete": "destroy"}
)

urlpatterns = [
    path("posts/<int:post_pk>/comments/", comment_list, name="comment-list"),
    path("posts/<int:post_pk>/comments/<int:pk>/", comment_detail, name="comment-detail"),
] + router.urls