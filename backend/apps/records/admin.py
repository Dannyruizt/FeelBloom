from django.contrib import admin

from .models import EmotionRecord


@admin.register(EmotionRecord)
class EmotionRecordAdmin(admin.ModelAdmin):
    list_display = ("patient", "emotion_id", "recorded_at")
    list_filter = ("emotion_id",)
    search_fields = ("patient__email",)
    date_hierarchy = "recorded_at"
    readonly_fields = ("id", "created_at", "updated_at")
