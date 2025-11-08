from django.contrib import admin

from .models import Booking, Guest, Hotel, Room


@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "country", "rating")
    list_filter = ("country", "city")
    search_fields = ("name", "city", "country")


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ("hotel", "room_number", "room_type", "capacity", "is_available")
    list_filter = ("hotel", "room_type", "is_available")
    search_fields = ("room_number", "hotel__name")


@admin.register(Guest)
class GuestAdmin(admin.ModelAdmin):
    list_display = ("first_name", "last_name", "email", "phone_number")
    search_fields = ("first_name", "last_name", "email")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("guest", "room", "check_in", "check_out", "status")
    list_filter = ("status", "check_in", "check_out")
    autocomplete_fields = ("guest", "room")
    search_fields = ("guest__first_name", "guest__last_name", "room__room_number")
