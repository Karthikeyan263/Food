import json
from datetime import date
from typing import Any, Dict

from django.core.exceptions import ValidationError
from django.db.models import Count
from django.forms.models import model_to_dict
from django.http import HttpResponse, JsonResponse
from django.utils.dateparse import parse_date
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt

from .models import Booking, Guest, Room


def home(request):
    """Basic landing page for the hotels application."""
    return HttpResponse("Welcome to the Hotels app!")


def _booking_to_dict(booking: Booking) -> Dict[str, Any]:
    """Serialize a booking model to a dict suitable for JSON responses."""
    base = model_to_dict(
        booking,
        fields=[
            "id",
            "check_in",
            "check_out",
            "status",
            "adults",
            "children",
            "special_requests",
        ],
    )
    base.update(
        {
            "guest": {
                "id": booking.guest_id,
                "first_name": booking.guest.first_name,
                "last_name": booking.guest.last_name,
                "email": booking.guest.email,
            },
            "room": {
                "id": booking.room_id,
                "room_number": booking.room.room_number,
                "room_type": booking.room.room_type,
                "hotel": booking.room.hotel.name,
            },
            "created_at": booking.created_at.isoformat(),
            "updated_at": booking.updated_at.isoformat(),
        }
    )
    return base


def _parse_date(value: Any, field_name: str) -> date:
    if not value:
        raise ValueError(f"{field_name} is required.")
    parsed = parse_date(str(value))
    if not parsed:
        raise ValueError(f"{field_name} must be a valid ISO date.")
    return parsed


def _load_payload(request) -> Dict[str, Any]:
    try:
        return json.loads(request.body or "{}")
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON: {exc}") from exc


def _validation_error_content(exc: ValidationError):
    if hasattr(exc, "message_dict"):
        return exc.message_dict
    if hasattr(exc, "messages"):
        return exc.messages
    return str(exc)


@method_decorator(csrf_exempt, name="dispatch")
class BookingListCreateView(View):
    """List existing bookings or create a new booking."""

    def get(self, request, *args, **kwargs):
        status = request.GET.get("status")
        queryset = Booking.objects.select_related("guest", "room__hotel")
        if status:
            queryset = queryset.filter(status=status)
        data = [_booking_to_dict(booking) for booking in queryset]
        return JsonResponse(data, safe=False, status=200)

    def post(self, request, *args, **kwargs):
        try:
            payload = _load_payload(request)
            guest = Guest.objects.get(pk=payload["guest_id"])
            room = Room.objects.get(pk=payload["room_id"])
            check_in = _parse_date(payload.get("check_in"), "check_in")
            check_out = _parse_date(payload.get("check_out"), "check_out")
            booking = Booking(
                guest=guest,
                room=room,
                check_in=check_in,
                check_out=check_out,
                status=payload.get("status", Booking.PENDING),
                adults=payload.get("adults", 1),
                children=payload.get("children", 0),
                special_requests=payload.get("special_requests", ""),
            )
            booking.save()
        except Guest.DoesNotExist:
            return JsonResponse({"error": "guest_id not found."}, status=404)
        except Room.DoesNotExist:
            return JsonResponse({"error": "room_id not found."}, status=404)
        except KeyError as exc:
            return JsonResponse({"error": f"Missing field: {exc.args[0]}."}, status=400)
        except ValueError as exc:
            return JsonResponse({"error": str(exc)}, status=400)
        except ValidationError as exc:
            return JsonResponse({"error": _validation_error_content(exc)}, status=400)
        except Exception as exc:  # pragma: no cover - fallback for unexpected errors
            return JsonResponse({"error": str(exc)}, status=400)

        return JsonResponse(_booking_to_dict(booking), status=201)


@method_decorator(csrf_exempt, name="dispatch")
class BookingDetailView(View):
    """Retrieve, update, or delete a single booking."""

    def get_object(self, pk: int) -> Booking:
        return Booking.objects.select_related("guest", "room__hotel").get(pk=pk)

    def get(self, request, pk, *args, **kwargs):
        try:
            booking = self.get_object(pk)
        except Booking.DoesNotExist:
            return JsonResponse({"error": "Booking not found."}, status=404)
        return JsonResponse(_booking_to_dict(booking), status=200)

    def put(self, request, pk, *args, **kwargs):
        return self._update(request, pk, partial=False)

    def patch(self, request, pk, *args, **kwargs):
        return self._update(request, pk, partial=True)

    def delete(self, request, pk, *args, **kwargs):
        try:
            booking = self.get_object(pk)
        except Booking.DoesNotExist:
            return JsonResponse({"error": "Booking not found."}, status=404)
        booking.delete()
        return HttpResponse(status=204)

    def _update(self, request, pk, partial: bool):
        try:
            booking = self.get_object(pk)
        except Booking.DoesNotExist:
            return JsonResponse({"error": "Booking not found."}, status=404)

        try:
            payload = _load_payload(request)
            if "guest_id" in payload:
                booking.guest = Guest.objects.get(pk=payload["guest_id"])
            if "room_id" in payload:
                booking.room = Room.objects.get(pk=payload["room_id"])
            if "check_in" in payload or not partial:
                booking.check_in = _parse_date(
                    payload.get("check_in"), "check_in"
                )
            if "check_out" in payload or not partial:
                booking.check_out = _parse_date(
                    payload.get("check_out"), "check_out"
                )
            if "status" in payload:
                booking.status = payload["status"]
            if "adults" in payload:
                booking.adults = payload["adults"]
            if "children" in payload:
                booking.children = payload["children"]
            if "special_requests" in payload:
                booking.special_requests = payload["special_requests"]
            booking.save()
        except Guest.DoesNotExist:
            return JsonResponse({"error": "guest_id not found."}, status=404)
        except Room.DoesNotExist:
            return JsonResponse({"error": "room_id not found."}, status=404)
        except ValueError as exc:
            return JsonResponse({"error": str(exc)}, status=400)
        except KeyError as exc:
            return JsonResponse({"error": f"Missing field: {exc.args[0]}."}, status=400)
        except ValidationError as exc:
            return JsonResponse({"error": _validation_error_content(exc)}, status=400)
        except Exception as exc:  # pragma: no cover
            return JsonResponse({"error": str(exc)}, status=400)

        return JsonResponse(_booking_to_dict(booking), status=200)


@method_decorator(csrf_exempt, name="dispatch")
class BookingAvailabilityView(View):
    """Return rooms that are free for a given date range."""

    def get(self, request, *args, **kwargs):
        check_in_raw = request.GET.get("check_in")
        check_out_raw = request.GET.get("check_out")
        hotel_id_raw = request.GET.get("hotel_id")
        hotel_id_raw = request.GET.get("hotel_id")

        try:
            check_in = _parse_date(check_in_raw, "check_in")
            check_out = _parse_date(check_out_raw, "check_out")
            if check_out <= check_in:
                raise ValueError("check_out must be after check_in.")
            hotel_id = int(hotel_id_raw) if hotel_id_raw else None
        except ValueError as exc:
            return JsonResponse({"error": str(exc)}, status=400)

        rooms = Room.objects.select_related("hotel").filter(is_available=True)
        if hotel_id is not None:
            rooms = rooms.filter(hotel_id=hotel_id)
        rooms = rooms.exclude(
            bookings__status__in=[Booking.PENDING, Booking.CONFIRMED],
            bookings__check_in__lt=check_out,
            bookings__check_out__gt=check_in,
        ).distinct()

        available_rooms = [
            {
                "id": room.id,
                "hotel_id": room.hotel_id,
                "hotel_name": room.hotel.name,
                "room_number": room.room_number,
                "room_type": room.room_type,
                "capacity": room.capacity,
                "price_per_night": str(room.price_per_night),
            }
            for room in rooms
        ]

        return JsonResponse(
            {
                "check_in": check_in.isoformat(),
                "check_out": check_out.isoformat(),
                "count": len(available_rooms),
                "available_rooms": available_rooms,
            },
            status=200,
        )


@method_decorator(csrf_exempt, name="dispatch")
class BookingSummaryView(View):
    """Provide aggregate booking statistics, optionally filtered by date range."""

    def get(self, request, *args, **kwargs):
        start_raw = request.GET.get("start_date")
        end_raw = request.GET.get("end_date")

        queryset = Booking.objects.all()
        try:
            start_date = _parse_date(start_raw, "start_date") if start_raw else None
            end_date = _parse_date(end_raw, "end_date") if end_raw else None
            if start_date:
                queryset = queryset.filter(check_in__gte=start_date)
            if end_date:
                queryset = queryset.filter(check_out__lte=end_date)
        except ValueError as exc:
            return JsonResponse({"error": str(exc)}, status=400)

        summary = queryset.values("status").annotate(total=Count("id"))
        by_status = {row["status"]: row["total"] for row in summary}

        return JsonResponse(
            {
                "start_date": start_date.isoformat() if start_date else None,
                "end_date": end_date.isoformat() if end_date else None,
                "total": queryset.count(),
                "by_status": by_status,
            },
            status=200,
        )
