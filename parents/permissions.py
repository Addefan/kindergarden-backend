from core.defaults import permissions


class ParentPermissions(permissions.NoPermissions):
    authorized_action = ('create', 'retrieve', 'list')
    self_actions = ('update', 'partial_update',)

    def has_permission(self, request, view):
        return any((
            view.action in self.authorized_action and self._is_authenticated(request),
            view.action in self.self_actions and self._is_authenticated,
        ))

    def has_object_permission(self, request, view, obj):
        return any((
            view.action in self.authorized_action and self._is_authenticated(request),
            view.action in self.self_actions and obj.user == request.user,
        ))


class ParentPassportPermissions(permissions.NoPermissions):
    authorized_action = ('create', 'list')
    self_actions = ('update', 'partial_update', 'retrieve')

    def has_permission(self, request, view):
        return any((
            view.action in self.authorized_action and self._is_authenticated(request),
            view.action in self.self_actions and self._is_authenticated(request),
        ))

    def has_object_permission(self, request, view, obj):
        return any((
            view.action in self.self_actions and obj.parent in request.user.parent_set.all(),
        ))
