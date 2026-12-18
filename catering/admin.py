from django.contrib import admin
from .models import Booking, MenuItem, Package, Review


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "is_veg", "available")
    list_filter = ("category", "is_veg", "available")
    search_fields = ("name",)


@admin.register(Package)
class PackageAdmin(admin.ModelAdmin):
    list_display = ("name", "price_per_head", "min_guests")
    filter_horizontal = ("items",)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "event_type", "event_date", "guests", "package", "estimate", "status")
    list_filter = ("status", "event_type", "event_date")
    search_fields = ("name", "phone", "email")
    list_editable = ("status",)
    actions = ["confirm", "cancel"]

    @admin.action(description="Mark selected as confirmed")
    def confirm(self, request, qs):
        qs.update(status="confirmed")

    @admin.action(description="Mark selected as cancelled")
    def cancel(self, request, qs):
        qs.update(status="cancelled")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("name", "rating", "event_type", "approved", "created")
    list_filter = ("approved", "rating")
    list_editable = ("approved",)
    actions = ["approve"]

    @admin.action(description="Approve selected reviews")
    def approve(self, request, qs):
        qs.update(approved=True)