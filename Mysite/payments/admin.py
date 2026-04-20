from django.contrib import admin
from .models import UserProfile, TokenTransaction


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'tokens')
    search_fields = ('user__email',)


@admin.register(TokenTransaction)
class TokenTransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'tokens', 'amount_cents', 'stripe_session_id', 'created_at')
    search_fields = ('user__email', 'stripe_session_id')
    ordering = ('-created_at',)
