
from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    username = None
    email = models.EmailField(unique=True, verbose_name='Email')
    is_active = models.BooleanField(default=False, verbose_name='Активен')
    token = models.CharField(max_length=100, blank=True, null=True, verbose_name='Токен подтверждения')

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        permissions = [
            ('can_view_all_users', 'Может просматривать список пользователей'),
            ('can_block_user', 'Может блокировать пользователей'),
        ]




