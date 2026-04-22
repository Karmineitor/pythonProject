from django.core.cache import cache
from .models import UserProfile

CACHE_TTL = 60


def user_tokens(request):
    if request.user.is_authenticated:
        cache_key = f'user_tokens_{request.user.id}'
        token_count = cache.get(cache_key)
        if token_count is None:
            profile, _ = UserProfile.objects.get_or_create(user=request.user)
            token_count = profile.tokens
            cache.set(cache_key, token_count, CACHE_TTL)
        return {'token_count': token_count}
    return {'token_count': 0}
