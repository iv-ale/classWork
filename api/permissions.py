from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsOwnerOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True

        if obj.owner_id == request.user.id:
            return True

        return request.method == "DELETE" and request.user.groups.filter(
            name="moderator"
        ).exists()
