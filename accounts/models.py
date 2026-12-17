

from django.db import models
from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin
)
from django.utils import timezone


# Custom User Manager
class UserManager(BaseUserManager):

    def create_user(self, email, name, password=None, **extra_fields):

        if not email:
            raise ValueError("Email address is required")

        if not password:
            raise ValueError("Password is required")

        if not name:
            raise ValueError("Name is required")

        email = self.normalize_email(email).lower()

        user = self.model(
            email=email,
            name=name,
            **extra_fields
        )

        # Hash the password before saving
        user.set_password(password)

        user.save(using=self._db)

        return user

    def create_superuser(self, email, name, password=None, **extra_fields):

        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True")

        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True")

        return self.create_user(
            email=email,
            name=name,
            password=password,
            **extra_fields
        )


# Custom User Model
class User(AbstractBaseUser, PermissionsMixin):

    email = models.EmailField(
        unique=True,
        max_length=255
    )

    name = models.CharField(max_length=100)

    is_active = models.BooleanField(default=True)

    is_staff = models.BooleanField(default=False)

    date_joined = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    # Login using email instead of username
    USERNAME_FIELD = "email"

    REQUIRED_FIELDS = ["name"]

    def __str__(self):
        return self.email
