from rest_framework import viewsets, status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Count, Exists, OuterRef, Q

from social_media.models import Post, Like, Comment
from social_media.permissions import IsAuthorOrReadOnly
from social_media.serializers import PostSerializer, CommentSerializer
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
        user_likes = Like.objects.filter(user=self.request.user, post_id=OuterRef("pk"))
        queryset = (
            super()
            .get_queryset()
            .annotate(
                likes_count=Count("likes", distinct=True),
                is_liked=Exists(user_likes),
                comments_count=Count("comments", distinct=True),
            )
        )

        if self.action == "scheduled":
            queryset = queryset.filter(
                author=self.request.user, is_published=False, scheduled_at__isnull=False
            ).order_by("scheduled_at", "id")
        elif self.action in ["retrieve", "update", "partial_update", "destroy"]:
            queryset = queryset.filter(
                Q(is_published=True) | Q(author=self.request.user)
            )
        else:
            queryset = queryset.filter(is_published=True).order_by("-created_at", "-id")

        if self.action == "my_posts":
            queryset = queryset.filter(author=self.request.user)
        elif self.action == "feed":
            queryset = queryset.filter(author__followers__follower=self.request.user)
        elif self.action == "liked":
            queryset = queryset.filter(likes__user=self.request.user)

        hashtag = self.request.query_params.get("hashtag")

        if hashtag and self.action in [
            "list",
            "my_posts",
            "feed",
            "liked",
            "scheduled",
        ]:
            hashtag = hashtag.strip().removeprefix("#").lower()
            queryset = queryset.filter(hashtags__name__exact=hashtag)

        return queryset

    @action(detail=False, methods=["get"])
    def feed(self, request):
        return self.list(request)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def like(self, request, pk=None):
        user = self.request.user
        post = self.get_object()
        _, created = Like.objects.get_or_create(user=user, post=post)

        if not created:
            raise ValidationError("You have already liked this post")

        return Response(status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["delete"], permission_classes=[IsAuthenticated])
    def unlike(self, request, pk=None):
        user = self.request.user
        post = self.get_object()
        like = get_object_or_404(user=user, post=post)
        like.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=False, methods=["get"])
    def liked(self, request):
        return self.list(request)

    @action(detail=False, methods=["get"])
    def scheduled(self, request):
        return self.list(request)


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated, IsAuthorOrReadOnly]

    def get_post(self):
        post_id = self.kwargs["post_pk"]
        post = get_object_or_404(Post, id=post_id, is_published=True)
        return post

    def get_queryset(self):
        post = self.get_post()
        queryset = super().get_queryset()
        queryset = queryset.filter(post=post)
        return queryset

    def perform_create(self, serializer):
        serializer.save(author=self.request.user, post=self.get_post())
