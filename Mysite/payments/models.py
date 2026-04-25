from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    tokens = models.PositiveIntegerField(default=3)

    def __str__(self):
        return f"{self.user.email} — {self.tokens} tokens"


class TokenTransaction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    tokens = models.PositiveIntegerField()
    amount_cents = models.PositiveIntegerField()
    stripe_session_id = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} — {self.tokens} tokens — {self.created_at:%Y-%m-%d %H:%M}"
