"""Permisos por rol. Sin token la API responde 401; con token pero sin el rol, 403."""

from rest_framework.permissions import IsAuthenticated

from apps.accounts.models import Role


class IsPatient(IsAuthenticated):
    message = "Solo los pacientes pueden hacer esta operación."

    def has_permission(self, request, view):
        return super().has_permission(request, view) and request.user.role == Role.PATIENT


class IsProfessional(IsAuthenticated):
    message = "Solo los profesionales pueden hacer esta operación."

    def has_permission(self, request, view):
        return super().has_permission(request, view) and request.user.role == Role.PROFESSIONAL
