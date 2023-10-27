from core.defaults import permissions


class ChildPermissions(permissions.NoPermissions):
    authorized_actions = ("list", "retrieve")
    parent_permissions_safe = ("create",)
    parent_permissions_unsafe = ("update", "partial_update", "destroy")

    def has_permission(self, request, view):
        return any(
            (
                view.action in self.authorized_actions and self._is_authenticated(request),
                view.action in self.parent_permissions_safe
                and self._is_authenticated(request)
                and request.user.role == "parent",
                view.action in self.parent_permissions_unsafe
                and self._is_authenticated(request)
                and request.user.role == "parent",
            )
        )

    def has_object_permission(self, request, view, obj):
        return any(
            (
                view.action in self.authorized_actions and self._is_authenticated(request),
                view.action in self.parent_permissions_safe
                and self._is_authenticated(request)
                and request.user.role == "parent",
                view.action in self.parent_permissions_unsafe
                and self._is_authenticated(request)
                and request.user.role == "parent"
                and obj.user == request.user,
            )
        )


class ChildInfoPermissions(permissions.NoPermissions):
    authorized_actions = ("anamnesis", "birth_certificate", "medical_data")

    def has_permission(self, request, view) -> bool:
        return any((self._is_authenticated(request),))

    def has_object_permission(self, request, view, obj) -> bool:
        return any((view.action in self.authorized_actions and self._is_authenticated(request),))


class ApplicationPermissions(permissions.NoPermissions):
    authorized_actions = (
        "create",
        "retrieve",
    )
    self_actions = (
        "update",
        "partial_update",
        "destroy",
    )

    def has_permission(self, request, view) -> bool:
        return any((self._is_authenticated(request),))

    def has_object_permission(self, request, view, obj) -> bool:
        return any(
            (
                view.action in self.authorized_actions and self._is_authenticated(request),
                view.action in self.self_actions and obj.child.user == request.user,
            )
        )
