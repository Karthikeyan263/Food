from django.core.exceptions import ValidationError
from django.db import models


class TimeStampedModel(models.Model):
    """Abstract base model with created/updated timestamps."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Hotel(TimeStampedModel):
    """Represents a hotel property."""

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    email = models.EmailField(blank=True)
    phone_number = models.CharField(max_length=32, blank=True)
    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=120)
    country = models.CharField(max_length=120)
    rating = models.DecimalField(max_digits=2, decimal_places=1, null=True, blank=True)

    class Meta:
        ordering = ("name",)
        verbose_name = "Hotel"
        verbose_name_plural = "Hotels"

    def __str__(self) -> str:
        return self.name


class Room(TimeStampedModel):
    """Hotel room with capacity and pricing metadata."""

    SINGLE = "single"
    DOUBLE = "double"
    SUITE = "suite"
    ROOM_TYPE_CHOICES = [
        (SINGLE, "Single"),
        (DOUBLE, "Double"),
        (SUITE, "Suite"),
    ]

    hotel = models.ForeignKey(
        Hotel,
        on_delete=models.CASCADE,
        related_name="rooms",
    )
    room_number = models.CharField(max_length=20)
    floor = models.PositiveIntegerField(default=1)
    room_type = models.CharField(
        max_length=16,
        choices=ROOM_TYPE_CHOICES,
        default=SINGLE,
    )
    capacity = models.PositiveIntegerField(default=1)
    price_per_night = models.DecimalField(max_digits=8, decimal_places=2)
    is_available = models.BooleanField(default=True)

    class Meta:
        ordering = ("hotel__name", "room_number")
        unique_together = ("hotel", "room_number")
        verbose_name = "Room"
        verbose_name_plural = "Rooms"

    def __str__(self) -> str:
        return f"{self.hotel.name} - {self.room_number}"


class Guest(TimeStampedModel):
    """Guest profile used for bookings."""

    first_name = models.CharField(max_length=120)
    last_name = models.CharField(max_length=120)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=32, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ("last_name", "first_name")
        verbose_name = "Guest"
        verbose_name_plural = "Guests"

    def __str__(self) -> str:
        return f"{self.first_name} {self.last_name}"


class Booking(TimeStampedModel):
    """Hotel booking linking a guest to a specific room."""

    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    STATUS_CHOICES = [
        (PENDING, "Pending"),
        (CONFIRMED, "Confirmed"),
        (CANCELLED, "Cancelled"),
    ]

    guest = models.ForeignKey(
        Guest,
        on_delete=models.CASCADE,
        related_name="bookings",
    )
    room = models.ForeignKey(
        Room,
        on_delete=models.PROTECT,
        related_name="bookings",
    )
    check_in = models.DateField()
    check_out = models.DateField()
    status = models.CharField(
        max_length=12,
        choices=STATUS_CHOICES,
        default=PENDING,
    )
    adults = models.PositiveIntegerField(default=1)
    children = models.PositiveIntegerField(default=0)
    special_requests = models.TextField(blank=True)

    class Meta:
        ordering = ("-check_in", "-created_at")
        constraints = [
            models.CheckConstraint(
                check=models.Q(check_out__gt=models.F("check_in")),
                name="booking_check_out_after_check_in",
            )
        ]
        verbose_name = "Booking"
        verbose_name_plural = "Bookings"

    def __str__(self) -> str:
        return f"Booking {self.pk} - {self.guest} ({self.check_in} to {self.check_out})"

    def clean(self) -> None:
        if self.check_out and self.check_in and self.check_out <= self.check_in:
            raise ValidationError("Check-out date must be after check-in date.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
