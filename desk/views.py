from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import FilteredRelation, Q
from .models import Slot, Booking
from .serializers import BookingInput


@api_view(["GET"])
def schedule(request):
    slots = Slot.objects.filter(starts_at__gt=timezone.now()).annotate(
        active=FilteredRelation("bookings", condition=Q(bookings__cancelled_at=None))
    ).order_by("starts_at", "advisor__name").values(
        "id", "starts_at", "advisor__name", "advisor__specialty", "active__id", "active__guest"
    )
    return Response({"slots": list(slots)})


@api_view(["POST"])
@transaction.atomic
def reserve(request, pk):
    payload = BookingInput(data=request.data)
    payload.is_valid(raise_exception=True)
    slot = get_object_or_404(Slot.objects.select_for_update(), pk=pk)
    if slot.starts_at <= timezone.now() or slot.bookings.filter(cancelled_at=None).exists():
        return Response({"detail": "This session is no longer available."}, status=409)
    booking = Booking.objects.create(slot=slot, **payload.validated_data)
    return Response({"booking": booking.pk}, status=201)


@api_view(["DELETE"])
def cancel(request, pk):
    changed = Booking.objects.filter(pk=pk, cancelled_at=None, slot__starts_at__gt=timezone.now()).update(cancelled_at=timezone.now())
    if not changed:
        return Response({"detail": "This reservation is no longer active."}, status=409)
    return Response(status=204)
