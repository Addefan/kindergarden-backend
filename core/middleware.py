from re import Pattern

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.http import HttpResponseRedirect
from django.utils.deprecation import MiddlewareMixin

from core.responses import Http401
from testing_system.services.regex import compile_ulr_regex_patterns
from users.enums import BaseUserRole
from users.models import BaseUser

EXEMPT_URLS = compile_ulr_regex_patterns('LOGIN_EXEMPT_URLS')
PARENT_EXEMPT_URLS = compile_ulr_regex_patterns('PARENT_EXEMPT_URLS')


class UserIsNotParentMiddleware(MiddlewareMixin):
    """
    Middleware that requires a user to be authenticated and not to be a parent to view any page other
    than LOGIN_URL. Exemptions to this requirement can optionally be specified
    in settings via a list of regular expressions in LOGIN_EXEMPT_URLS (which
    you can copy from your urls.py).

    Requires authentication middleware and template context processors to be
    loaded. You'll get an error if they aren't.
    """
    root = "/testing_system/"

    @staticmethod
    def does_path_match_urls(path: str, urls: list[Pattern]) -> bool:
        return any(m.match(path) for m in urls)

    def process_request(self, request):
        assert hasattr(request, 'user'), "UserIsNotParentMiddleware\
 requires authentication middleware to be installed. Edit your\
 MIDDLEWARE_CLASSES setting to insert\
 'django.contrib.auth.middleware.AuthenticationMiddleware'. If that doesn't\
 work, ensure your TEMPLATE_CONTEXT_PROCESSORS setting includes\
 'django.core.context_processors.auth'."
        path = request.path_info
        if not path.startswith(self.root) or path == settings.LOGIN_URL:
            return
        else:
            path = path.split(self.root)[1].lstrip("/")
        user: BaseUser = request.user
        if not user.is_authenticated and not self.does_path_match_urls(path, EXEMPT_URLS):
            # TODO redirect to frontend authorization page
            return Http401()
        elif user.role == BaseUserRole.PARENT:
            if not self.does_path_match_urls(path, PARENT_EXEMPT_URLS):
                raise PermissionDenied()

            child_id = request.GET.get("child_id")
            is_parent = user.is_user_child_parent(child_id)

            if not is_parent:
                raise PermissionDenied()
