from rest_framework.authtoken.models import Token


def user_token_exists(user):
    token_list = Token.objects.filter(user=user)
    if len(token_list) < 1:
        return False
    return True
