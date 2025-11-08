from django.urls import path

from . import views

app_name = "hotels"

urlpatterns = [
    path("", views.home, name="home"),
    path(
        "bookings/",
        views.BookingListCreateView.as_view(),
        name="booking-list",
    ),
    path(
        "bookings/availability/",
        views.BookingAvailabilityView.as_view(),
        name="booking-availability",
    ),
    path(
        "bookings/summary/",
        views.BookingSummaryView.as_view(),
        name="booking-summary",
    ),
    path(
        "bookings/<int:pk>/",
        views.BookingDetailView.as_view(),
        name="booking-detail",
    ),
]


