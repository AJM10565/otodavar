from django.contrib import admin

from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("hebrew_name", "user")
    search_fields = ("hebrew_name",)
