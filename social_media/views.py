from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter

from social_media.models import Post
from social_media.permissions import IsAuthorOrReadOnly
from social_media.serializers import PostSerializer
from social_media.pagination import PostPagination


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all().prefetch_related("hashtags")
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticated, IsAuthorOrReadOnly]
    filter_backends = (SearchFilter,)
    search_fields = ["content"]
    pagination_class = PostPagination

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(detail=False, methods=["get"], url_path="my-posts")
    def my_posts(self, request):
        return self.list(request)

    def get_queryset(self):
        queryset = super().get_queryset()

        if self.action == "my_posts":
            queryset = queryset.filter(author=self.request.user)
        elif self.action == "feed":
            queryset = queryset.filter(author__followers__follower=self.request.user)

        hashtag = self.request.query_params.get("hashtag")

        if hashtag and self.action in ["list", "my_posts", "feed"]:
            hashtag = hashtag.strip().removeprefix("#").lower()
            queryset = queryset.filter(hashtags__name__exact=hashtag)

        return queryset

    @action(detail=False, methods=["get"])
    def feed(self, request):
        return self.list(request)
