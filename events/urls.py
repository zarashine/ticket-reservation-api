from django.urls import path
from .views import VenueListView, EventListView

urlpatterns = [
    path('venues/', VenueListView.as_view(), name='venue-list'),
    path('events/', EventListView.as_view(), name='event-list'),
]