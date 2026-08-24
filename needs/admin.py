from django.contrib import admin

from .models import (
    BroadCategory,
    CanonicalTag,
    Need,
    NeedTag,
    NormalizationRule,
    ResourceLink,
)


@admin.register(BroadCategory)
class BroadCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "display_order")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(CanonicalTag)
class CanonicalTagAdmin(admin.ModelAdmin):
    list_display = ("name", "broad_category", "status")
    list_filter = ("status", "broad_category")
    search_fields = ("name", "slug")
    actions = ["make_active"]

    @admin.action(description="Promote selected tags to active")
    def make_active(self, request, queryset):
        queryset.update(status=CanonicalTag.STATUS_ACTIVE)


@admin.register(NormalizationRule)
class NormalizationRuleAdmin(admin.ModelAdmin):
    list_display = ("pattern", "match_type", "canonical_tag", "priority")
    list_filter = ("match_type", "canonical_tag__broad_category")


@admin.register(ResourceLink)
class ResourceLinkAdmin(admin.ModelAdmin):
    list_display = ("label", "broad_category", "is_partner", "display_order")
    list_filter = ("broad_category", "is_partner")


@admin.register(Need)
class NeedAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "broad_category", "created_at")
    list_filter = ("broad_category",)


admin.site.register(NeedTag)
