from rest_framework.request import Request

from core.defaults import permissions
from kindergarten.models import (
    Group,
    GroupVisit,
    GroupTask,
    TaskFile,
    CourseEventTask,
    CourseEventTaskMark,
)


class ParentPermissionMixin(permissions.NoPermissions):
    parent_actions = ("retrieve", "list")
    parent_unsafe_actions = ("destroy",)
    specialist_actions = ("retrieve", "list")

    def has_permission(self, request, view) -> bool:
        return any(
            (
                view.action in self.parent_actions
                and self._is_authenticated(request)
                and request.user.role == "parent",
                view.action in self.parent_unsafe_actions
                and self._is_authenticated(request)
                and request.user.role == "parent",
                view.action in self.specialist_actions
                and self._is_authenticated(request)
                and request.user.role == "specialist",
                self._is_superuser(request),
            )
        )

    def has_object_permission(self, request, view, obj: CourseEventTaskMark) -> bool:
        return any(
            (
                view.action in self.parent_actions
                and self._is_authenticated(request)
                and request.user.role == "parent",
                view.action in self.parent_unsafe_actions
                and self._is_authenticated(request)
                and request.user.role == "parent"
                and obj.assignee == request.user,
                view.action in self.specialist_actions
                and self._is_authenticated(request)
                and request.user.role == "specialist",
                self._is_superuser(request),
            )
        )


class VbmappPermissions(permissions.NoPermissions):
    anonymous_actions = (
        "list",
        "retrieve",
    )
    specialist_actions = ("create", "update", "partial_update", "destroy", "get_dates")

    def has_permission(self, request, view) -> bool:
        return any(
            (
                view.action in self.anonymous_actions,
                view.action in self.specialist_actions
                and self._is_authenticated(request)
                and request.user.role == "specialist",
                self._is_superuser(request),
            )
        )

    def has_object_permission(self, request, view, obj) -> bool:
        return any(
            (
                view.action in self.specialist_actions and request.user.role == "specialist",
                view.action in self.anonymous_actions,
                self._is_superuser(request),
            )
        )


class CoursePermissions(permissions.NoPermissions):
    anonymous_actions = (
        "list",
        "retrieve",
    )

    def has_permission(self, request, view) -> bool:
        return any((view.action in self.anonymous_actions,))

    def has_object_permission(self, request, view, obj) -> bool:
        return any((view.action in self.anonymous_actions,))


class GroupPermissions(permissions.NoPermissions):
    designated_actions = ("list", "retrieve")

    def has_permission(self, request, view) -> bool:
        return any(
            (
                view.action in self.designated_actions
                and self._is_authenticated(request)
                and request.user.role in ["specialist", "superuser"],
            )
        )

    def has_object_permission(self, request, view, obj: Group) -> bool:
        return any(
            (
                view.action in self.designated_actions
                and self._is_authenticated(request)
                and request.user.role == "specialist"
                and self.works_with_group(request, obj),
                view.action in self.designated_actions and self._is_superuser(request),
            )
        )

    def works_with_group(self, request, obj: Group):
        return request.user.specialist in obj.specialists.all()


class GroupVisitPermissions(permissions.NoPermissions):
    parent_permissions = ("list", "retrieve")
    designated_actions = ("list", "retrieve", "count", "holidays", "create", "update", "partial_update", "destroy")

    def has_permission(self, request, view) -> bool:
        return any(
            (
                view.action in self.parent_permissions
                and self._is_authenticated(request)
                and request.user.role == "parent",
                view.action in self.designated_actions
                and self._is_authenticated(request)
                and request.user.role in ["specialist", "superuser"],
            )
        )

    def has_object_permission(self, request, view, obj: GroupVisit) -> bool:
        return any(
            (
                view.action in self.parent_permissions
                and self._is_authenticated(request)
                and request.user.role == "parent",
                view.action in self.designated_actions
                and self._is_authenticated(request)
                and request.user.role == "specialist"
                and self.works_with_group(request, obj),
                view.action in self.designated_actions and self._is_superuser(request),
            )
        )

    def works_with_group(self, request, obj: GroupVisit):
        return request.user.specialist in obj.child.group.specialists.all()


class CourseVisitPermissions(permissions.NoPermissions):
    authorized_actions = ("list", "retrieve", "count")
    specialist_actions = (
        "create",
        "update",
        "partial_update",
        "destroy",
    )

    def has_permission(self, request, view) -> bool:
        return any(
            (
                view.action in self.authorized_actions and self._is_authenticated(request),
                view.action in self.specialist_actions
                and self._is_authenticated(request)
                and request.user.role == "specialist",
                request.user.role == "superuser",
            )
        )

    def has_object_permission(self, request, view, obj) -> bool:
        return any(
            (
                view.action in self.authorized_actions and self._is_authenticated(request),
                view.action in self.specialist_actions
                and self._is_authenticated(request)
                and request.user.role == "specialist"
                and obj.course.specialist == request.user,
            )
        )


class IndividualVisitPermissions(CourseVisitPermissions):
    def has_object_permission(self, request, view, obj) -> bool:
        return any(
            (
                view.action in self.authorized_actions and self._is_authenticated(request),
                view.action in self.specialist_actions
                and self._is_authenticated(request)
                and request.user.role == "specialist"
                and obj.course_event.course.specialist.user == request.user,
                request.user.role == "superuser",
            )
        )


class GroupTaskPermissions(permissions.NoPermissions):
    parent_actions = ("retrieve", "set_mark", "list")
    specialist_actions = ("create", "list", "retrieve", "update", "partial_update", "destroy", "set_mark")

    def has_permission(self, request, view) -> bool:
        return any(
            (
                view.action in self.parent_actions
                and self._is_authenticated(request)
                and request.user.role == "parent",
                view.action in self.specialist_actions
                and self._is_authenticated(request)
                and request.user.role == "specialist",
                self._is_superuser(request),
            )
        )

    def has_object_permission(self, request, view, obj) -> bool:
        return any(
            (
                view.action in self.parent_actions
                and self._is_authenticated(request)
                and request.user.role == "parent"
                and self.child_in_group(request, obj),
                view.action in self.specialist_actions
                and self._is_authenticated(request)
                and request.user.role == "specialist"
                and self.works_with_group(request, obj),
                self._is_superuser(request),
            )
        )

    def child_in_group(self, request: Request, obj: GroupTask):
        children = obj.group.child_set.all()
        for child in request.user.child_set.all():
            if child in children:
                return True

        return False

    def works_with_group(self, request: Request, obj: GroupTask):
        return request.user.specialist in obj.group.specialists.all()


class TaskFilePermissions(permissions.NoPermissions):
    parent_actions = ("retrieve", "list")
    specialist_safe_actions = ("retrieve", "list")
    specialist_unsafe_actions = ("create", "destroy")

    def has_permission(self, request, view) -> bool:
        return any(
            (
                view.action in self.parent_actions
                and self._is_authenticated(request)
                and request.user.role == "parent",
                view.action in self.specialist_safe_actions
                and self._is_authenticated(request)
                and request.user.role == "specialist",
                view.action in self.specialist_unsafe_actions
                and self._is_authenticated(request)
                and request.user.role == "specialist",
                self._is_superuser(request),
            )
        )

    def has_object_permission(self, request, view, obj: TaskFile) -> bool:
        return any(
            (
                view.action in self.specialist_safe_actions
                and self._is_authenticated(request)
                and request.user.role == "specialist",
                view.action in self.specialist_unsafe_actions
                and self._is_authenticated(request)
                and request.user.role == "specialist"
                and obj.created_by == request.user.specialist,
                self._is_superuser(request),
            )
        )


class TaskMarkPermissions(ParentPermissionMixin):
    parent_actions = (
        "retrieve",
        "list",
    )
    parent_unsafe_actions = ("destroy",)
    specialist_actions = (
        "retrieve",
        "list",
    )


class CourseTaskPermissions(permissions.NoPermissions):
    parent_actions = ("retrieve", "set_mark", "list")
    specialist_actions = (
        "create",
        "list",
        "retrieve",
        "update",
        "partial_update",
        "destroy",
    )

    def has_permission(self, request, view) -> bool:
        return any(
            (
                view.action in self.parent_actions
                and self._is_authenticated(request)
                and request.user.role == "parent",
                view.action in self.specialist_actions
                and self._is_authenticated(request)
                and request.user.role == "specialist",
                self._is_superuser(request),
            )
        )

    def has_object_permission(self, request, view, obj) -> bool:
        return any(
            (
                view.action in self.parent_actions
                and self._is_authenticated(request)
                and request.user.role == "parent"
                and self.child_attends_course(request, obj),
                view.action in self.specialist_actions
                and self._is_authenticated(request)
                and request.user.role == "specialist"
                and self.heads_course(request, obj),
                self._is_superuser(request),
            )
        )

    def child_attends_course(self, request: Request, obj: CourseEventTask):
        children = obj.course_event.course.attenders.all()
        for child in request.user.child_set.all():
            if child in children:
                return True

        return False

    def heads_course(self, request: Request, obj: CourseEventTask):
        return request.user.specialist == obj.course_event.course.specialist


class CourseTaskMarkPermissions(ParentPermissionMixin):
    parent_actions = (
        "retrieve",
        "list",
    )
    parent_unsafe_actions = ("destroy",)
    specialist_actions = (
        "retrieve",
        "list",
    )


class LessonPermissions(ParentPermissionMixin):
    parent_actions = (
        "retrieve",
        "list",
    )
    parent_unsafe_actions = tuple()
    specialist_actions = (
        "retrieve",
        "list",
        "destroy",
        "update",
        "partial_update",
        "create",
        "get_educational_activities",
        "delete_educational_activities",
        "post_educational_activities",
    )


class HomeWorkPermissions(ParentPermissionMixin):
    parent_actions = (
        "retrieve",
        "list",
    )
    parent_unsafe_actions = tuple()
    specialist_actions = ("retrieve", "list", "destroy", "update", "partial_update", "create")


class LessonCommentPermissions(permissions.NoPermissions):
    specialist_actions = ("create", "list", "retrieve")
    specialist_unsafe_actions = ("update", "partial_update", "destroy")
    parent_actions = ("list", "retrieve")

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


class MenuPermissions(ParentPermissionMixin):
    parent_actions = (
        "retrieve",
        "list",
    )
    parent_unsafe_actions = tuple()
    specialist_actions = (
        "retrieve",
        "list",
        "create",
        "update",
        "partial_update",
        "destroy",
    )
