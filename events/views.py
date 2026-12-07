from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated

from .models import Event, Reservation, Seat, Venue
from .permissions import IsAdminOrReadOnly
from .serializers import (
    EventSerializer,
    RegisterSerializer,
    ReserveSeatSerializer,
    SeatSerializer,
    VenueSerializer,
)
from .services import is_seat_taken


class VenueListView(generics.ListCreateAPIView):
    queryset = Venue.objects.order_by("name", "id")
    serializer_class = VenueSerializer
    permission_classes = [IsAdminOrReadOnly]


class EventListView(generics.ListCreateAPIView):
    queryset = Event.objects.order_by("start_time", "id")
    serializer_class = EventSerializer
    permission_classes = [IsAdminOrReadOnly]


class SeatListView(generics.ListCreateAPIView):
    queryset = Seat.objects.order_by("venue_id", "seat_number", "id")
    serializer_class = SeatSerializer
    permission_classes = [IsAdminOrReadOnly]


class RegisterView(generics.CreateAPIView):
    queryset = get_user_model().objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class ReservationListCreateView(generics.ListCreateAPIView):
    serializer_class = ReserveSeatSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Reservation.objects.filter(user=self.request.user).order_by("-created_at", "id")

    def perform_create(self, serializer):
        event = serializer.validated_data["event"]
        seat = serializer.validated_data["seat"]

        with transaction.atomic():
            Seat.objects.select_for_update().get(pk=seat.pk)

            if is_seat_taken(event, seat):
                raise ValidationError("The selected seat is already reserved.")

            serializer.save(
                user=self.request.user,
                expires_at=timezone.now() + timedelta(minutes=10),
            )