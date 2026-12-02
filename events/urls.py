from django.urls import path
from .views import ReservationListCreateView, SeatListView, VenueListView, EventListView, RegisterView

urlpatterns = [
    path('venues/', VenueListView.as_view(), name='venue-list'),
    path('events/', EventListView.as_view(), name='event-list'),
    path('seats/', SeatListView.as_view(), name='seat-list'),
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("reservations/", ReservationListCreateView.as_view(), name="reservation_list"),
]