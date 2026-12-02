from django.shortcuts import render
from rest_framework import generics
from .models import Venue, Event
from .serializers import EventSerializer, VenueSerializer

# Create your views here.
class VenueListView(generics.ListAPIView):
    queryset = Venue.objects.all()
    serializer_class = VenueSerializer

class EventListView(generics.ListAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
