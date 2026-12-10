from django.contrib import admin

from .models import Device


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ("user", "platform", "updated_at")
    search_fields = ("user__email",)
    readonly_fields = ("created_at", "updated_at")
