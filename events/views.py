from django.shortcuts import render
from rest_framework import generics
from .models import Venue, Event
from .serializers import EventSerializer, VenueSerializer, SeatSerializer, RegisterSerializer
from rest_framework.permissions import AllowAny
from django.contrib.auth import get_user_model

# Create your views here.
class VenueListView(generics.ListAPIView):
    queryset = Venue.objects.all()
    serializer_class = VenueSerializer

class EventListView(generics.ListAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer

class SeatListView(generics.ListAPIView):
    queryset = Event.objects.prefetch_related('seat_set').all()
    serializer_class = SeatSerializer

class RegisterView(generics.CreateAPIView):
    queryset = get_user_model().objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
