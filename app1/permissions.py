from rest_framework.permissions import BasePermission


class HasRole(BasePermission):
    allowed_roles = ()

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        profile = getattr(request.user, "profile", None)
        return profile is not None and profile.role in self.allowed_roles


class IsStudent(HasRole):
    allowed_roles = ("STUDENT",)


class IsRecruiter(HasRole):
    allowed_roles = ("RECRUITER",)


class IsPlacementOfficer(HasRole):
    allowed_roles = ("PLACEMENT_OFFICER", "ADMIN")

    def has_permission(self, request, view):
        if request.user and request.user.is_authenticated and request.user.is_superuser:
            return True
        return super().has_permission(request, view)


class IsAdminRole(HasRole):
    allowed_roles = ("ADMIN",)

    def has_permission(self, request, view):
        if request.user and request.user.is_authenticated and request.user.is_superuser:
            return True
        return super().has_permission(request, view)


class IsVerifiedRecruiter(IsRecruiter):
    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        recruiter_profile = getattr(request.user, "recruiter_profile", None)
        return recruiter_profile is not None and recruiter_profile.is_verified
