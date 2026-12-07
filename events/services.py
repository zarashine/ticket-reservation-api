from django.db.models import Q
from django.utils import timezone

from .models import Reservation, Status

def is_seat_taken(event, seat):
    return Reservation.objects.filter(
        Q(status=Status.CONFIRMED)
        | Q(status=Status.PENDING, expires_at__gt=timezone.now()),
        event=event,
        seat=seat,
    ).exists()