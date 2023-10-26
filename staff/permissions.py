from core.defaults import permissions


class FeedbackPermissions(permissions.NoPermissions):
    specialist_actions = ["create", "list", "retrieve"]
    specialist_unsafe_actions = ["update", "partial_update", "destroy"]
    parent_actions = ["list", "retrieve"]

    def has_permission(self, request, view) -> bool:
        return any(
            (
                view.action in self.specialist_actions and request.user.role == "specialist",
                view.action in self.specialist_unsafe_actions and request.user.role == "specialist",
                view.action in self.parent_actions and request.user.role == "parent",
                self._is_superuser(request),
            )
        )

    def has_object_permission(self, request, view, obj) -> bool:
        return any(
            (
                view.action in self.specialist_actions and request.user.role == "specialist",
                view.action in self.specialist_unsafe_actions and request.user.role == "specialist",
                view.action in self.parent_actions and request.user.role == "parent",
                self._is_superuser(request),
            )
        )
