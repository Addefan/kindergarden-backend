from django.contrib.auth.backends import ModelBackend

from users.models import BaseUser


class EmailAuthBackend(ModelBackend):
    """Авторизация по email."""

    user_class = BaseUser

    def authenticate(self, request, username=None, password=None, **kwargs):
        email = kwargs.get('email')
        get_kwargs = {}

        if email is not None:
            get_kwargs['email'] = email
        elif username is not None:
            get_kwargs['username'] = username

        try:
            print(kwargs)
            user = self.user_class.objects.get(**get_kwargs)
        except self.user_class.DoesNotExist:
            return None

        if user.check_password(password):
            return user


