from rest_framework import status
from rest_framework import generics, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.settings import api_settings
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter
from django.shortcuts import get_object_or_404

from user.models import Profile
from social_media.models import Follow
from user.permissions import IsOwnerOrReadOnly
from user.serializers import UserSerializer, AuthTokenSerializer, ProfileSerializer


class CreateUserView(generics.CreateAPIView):
    serializer_class = UserSerializer
    permission_classes = (AllowAny,)


class CreateTokenView(ObtainAuthToken):
    serializer_class = AuthTokenSerializer
    permission_classes = (AllowAny,)
    renderer_classes = api_settings.DEFAULT_RENDERER_CLASSES


class LogoutView(APIView):
    def post(self, request):
        token = request.auth
        token.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProfileViewSet(viewsets.ModelViewSet):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer
    permission_classes = (IsAuthenticated, IsOwnerOrReadOnly)
    filter_backends = (SearchFilter,)
    search_fields = ("username", "user__first_name", "user__last_name")

    def perform_create(self, serializer):
        user = self.request.user
        if self.queryset.filter(user=user).exists():
            raise ValidationError("User already has a profile")
        serializer.save(user=user)

    @action(detail=False, methods=["get"])
    def me(self, request):
        profile = get_object_or_404(Profile, user=request.user)
        serializer = self.get_serializer(profile)
        return Response(serializer.data)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def follow(self, request, pk=None):
        follower = self.request.user
        following = self.get_object().user

        if follower == following:
            raise ValidationError("You cannot follow yourself")

        follow, created = Follow.objects.get_or_create(
            follower=follower, following=following
        )

        if not created:
            raise ValidationError("You are already following this user")

        return Response(status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["delete"], permission_classes=[IsAuthenticated])
    def unfollow(self, request, pk=None):
        follower = self.request.user
        following = self.get_object().user
        follow = get_object_or_404(Follow, follower=follower, following=following)
        follow.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["get"])
    def followers(self, request, pk=None):
        target_user = self.get_object().user
        followers = Profile.objects.filter(user__following__following=target_user)
        serializer = self.get_serializer(followers, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["get"])
    def following(self, request, pk=None):
        target_user = self.get_object().user
        following_profiles = Profile.objects.filter(
            user__followers__follower=target_user
        )
        serializer = self.get_serializer(following_profiles, many=True)
        return Response(serializer.data)
