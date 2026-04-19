from .models import UserProfile


def user_tokens(request):
    if request.user.is_authenticated:
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        return {'token_count': profile.tokens}
    return {'token_count': 0}
