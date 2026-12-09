from django.conf import settings
from django.db import models


class Post(models.Model):
    title = models.CharField(
        max_length=200,
        help_text="Заголовок публикации (не более 200 символов)",
    )
    content = models.TextField(
        help_text="Текст публикации",
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="posts",
        help_text="Автор публикации; назначается автоматически по JWT-токену",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
