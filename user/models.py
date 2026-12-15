from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings

from user.managers import UserManager


class User(AbstractUser):
    username = None
    email = models.EmailField(unique=True)
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    objects = UserManager()

    def __str__(self):
        return self.email


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile'
    )
    username = models.CharField(max_length=50, unique=True)
    photo = models.ImageField(upload_to="profile_pics", blank=True)
    bio = models.TextField(blank=True)

    def __str__(self):
        return self.username
