from rest_framework import serializers
from social_media.models import Post, Hashtag, Comment

from django.db import transaction
from django.utils import timezone


class HashtagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hashtag
        fields = ["id", "name"]
        read_only_fields = ["id"]


class PostSerializer(serializers.ModelSerializer):
    hashtags = HashtagSerializer(many=True, read_only=True)
    hashtag_names = serializers.ListField(
        child=serializers.CharField(max_length=51),
        write_only=True,
        required=False,
        allow_empty=True,
    )
    likes_count = serializers.IntegerField(read_only=True, default=0)
    is_liked = serializers.BooleanField(read_only=True, default=False)
    comments_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Post
        fields = [
            "id",
            "author",
            "content",
            "image",
            "hashtags",
            "hashtag_names",
            "likes_count",
            "is_liked",
            "comments_count",
            "created_at",
            "updated_at",
            "scheduled_at",
            "is_published",
        ]
        read_only_fields = ["id", "author", "created_at", "updated_at", "is_published"]

    def validate_hashtag_names(self, value):
        normalized_hashtags = []

        for hashtag in value:
            hashtag = hashtag.strip().removeprefix("#").lower()
            if not (0 < len(hashtag) < 51):
                raise serializers.ValidationError(
                    "Hashtag must be between 1 and 50 characters"
                )
            if not all(char.isalnum() or char == "_" for char in hashtag):
                raise serializers.ValidationError(
                    "Hashtags can only contain letters, numbers and underscores"
                )
            if hashtag not in normalized_hashtags:
                normalized_hashtags.append(hashtag)

        return normalized_hashtags

    def _set_hashtags(self, post, hashtag_names):
        hashtags = []

        for hashtag_name in hashtag_names:
            hashtag, _ = Hashtag.objects.get_or_create(name=hashtag_name)
            hashtags.append(hashtag)

        post.hashtags.set(hashtags)

    def validate_scheduled_at(self, value):
        if self.instance and self.instance.is_published and value is not None:
            raise serializers.ValidationError("You cannot schedule published post")
        if value is not None and value <= timezone.now():
            raise serializers.ValidationError("Scheduled time must be in the future")
        return value

    @transaction.atomic
    def create(self, validated_data):
        hashtag_names = validated_data.pop("hashtag_names", [])
        scheduled_at = validated_data.get("scheduled_at")
        validated_data["is_published"] = scheduled_at is None
        post = Post.objects.create(**validated_data)
        self._set_hashtags(post, hashtag_names)
        return post

    @transaction.atomic
    def update(self, instance, validated_data):
        hashtag_names = validated_data.pop("hashtag_names", None)
        if "scheduled_at" in validated_data:
            validated_data["is_published"] = validated_data["scheduled_at"] is None
        post = super().update(instance, validated_data)

        if hashtag_names is not None:
            self._set_hashtags(post, hashtag_names)

        return post


class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ["id", "author", "post", "content", "created_at", "updated_at"]
        read_only_fields = ["id", "author", "post", "created_at", "updated_at"]
