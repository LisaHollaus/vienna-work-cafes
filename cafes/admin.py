from django.contrib import admin

from .models import Cafe, Comment, Rating, Report, Source


@admin.register(Cafe)
class CafeAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "osm_id",
        "is_hidden",
        "is_suggested",
        "is_approved",
        "last_confirmed",
    )
    list_filter = ("is_hidden", "is_suggested", "is_approved", "city")
    search_fields = ("name", "address", "osm_id")
    readonly_fields = ("osm_id", "osm_type", "created_at", "updated_at")
    fieldsets = (
        ("Identity", {
            "fields": (
                "osm_id",
                "osm_type",
                "name",
                "latitude",
                "longitude",
                "address",
                "postcode",
                "city",
            )
        }),
        ("Details", {
            "fields": (
                "website",
                "phone",
                "opening_hours",
                "wheelchair",
                "outdoor_seating",
                "wifi",
                "sockets",
                "quietness",
                "comfort",
                "price_level",
            )
        }),
        ("Moderation", {
            "fields": (
                "is_hidden",
                "is_suggested",
                "is_approved",
                "locally_edited_fields",
                "last_confirmed",
                "created_at",
                "updated_at",
            )
        }),
    )


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ("cafe", "nickname", "visit_date", "is_hidden", "created_at")
    list_filter = ("is_hidden",)
    search_fields = ("nickname", "cafe__name")


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("cafe", "nickname", "held_for_review", "is_hidden", "created_at")
    list_filter = ("held_for_review", "is_hidden")
    search_fields = ("nickname", "body", "cafe__name")


@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "cafe", "source_published_at", "created_at")
    search_fields = ("title", "author", "cafe__name")


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ("target", "reason", "status", "created_at")
    list_filter = ("reason", "status")
