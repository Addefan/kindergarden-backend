from core.defaults import permissions


class VbmappPermissions(permissions.NoPermissions):
    anonymous_actions = ('list', 'retrieve',)
    specialist_actions = ('create', 'update', 'partial_update', 'delete')

    def has_permission(self, request, view) -> bool:
        return any((
            view.action in self.anonymous_actions,
            view.action in self.specialist_actions and self._is_authenticated(
                request) and request.user.role == 'specialist',
        ))

    def has_object_permission(self, request, view, obj) -> bool:
        return any((
            view.action in self.specialist_actions and request.user.role == 'specialist',
            view.action in self.anonymous_actions
        ))


class GroupAndCoursePermissions(permissions.NoPermissions):
    anonymous_actions = ('list', 'retrieve',)

    def has_permission(self, request, view) -> bool:
        return any((
            view.action in self.anonymous_actions,
        ))

    def has_object_permission(self, request, view, obj) -> bool:
        return any((
            view.action in self.anonymous_actions,
        ))


class GroupVisitPermissions(permissions.NoPermissions):
    authorized_actions = ('list', 'retrieve', 'count', 'holidays',)
    specialist_actions = ('create', 'update', 'partial_update', 'delete')

    def has_permission(self, request, view) -> bool:
        return any((
            view.action in self.authorized_actions and self._is_authenticated(request),
            view.action in self.specialist_actions and self._is_authenticated(
                request) and request.user.role == 'specialist',
        ))

    def has_object_permission(self, request, view, obj) -> bool:
        return any((
            view.action in self.authorized_actions and self._is_authenticated(request),
            view.action in self.specialist_actions and self._is_authenticated(
                request) and request.user.role == 'specialist',
        ))


class CourseVisitPermissions(permissions.NoPermissions):
    authorized_actions = ('list', 'retrieve', 'count')
    specialist_actions = ('create', 'update', 'partial_update', 'delete',)

    def has_permission(self, request, view) -> bool:
        return any((
            view.action in self.authorized_actions and self._is_authenticated(request),
            view.action in self.specialist_actions and self._is_authenticated(
                request) and request.user.role == 'specialist',
        ))

    def has_object_permission(self, request, view, obj) -> bool:
        return any((
            view.action in self.authorized_actions and self._is_authenticated(request),
            view.action in self.specialist_actions and self._is_authenticated(
                request) and request.user.role == 'specialist' and obj.course.specialist == request.user,
        ))
