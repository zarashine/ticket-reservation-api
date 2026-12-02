from django.shortcuts import render
from rest_framework import generics
from .models import Reservation, Venue, Event
from .serializers import EventSerializer, ReserveSeatSerializer, VenueSerializer, SeatSerializer, RegisterSerializer
from rest_framework.permissions import AllowAny
from django.contrib.auth import get_user_model
from .premission import IsAdminOrReadOnly
from datetime import timedelta
from django.utils import timezone
from rest_framework.permissions import IsAuthenticated

# Create your views here.
class VenueListView(generics.ListCreateAPIView):
    queryset = Venue.objects.all()
    serializer_class = VenueSerializer
    permission_classes = [IsAdminOrReadOnly]

class EventListView(generics.ListCreateAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer

class SeatListView(generics.ListCreateAPIView):
    queryset = Event.objects.prefetch_related('seat_set').all()
    serializer_class = SeatSerializer

class RegisterView(generics.CreateAPIView):
    queryset = get_user_model().objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

class ReservationListCreateView(generics.ListCreateAPIView):
    serializer_class = ReserveSeatSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Reservation.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user, expires_at=timezone.now() + timedelta(minutes=10))
