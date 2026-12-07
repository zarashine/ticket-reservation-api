from datetime import timedelta
import threading

from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TransactionTestCase
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework.test import APITestCase

from .models import Event, Seat, Venue, Reservation, Status

User = get_user_model()

class ReservationAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="ali", password="password123")
        self.venue = Venue.objects.create(name="Hall A", capacity=10)
        self.other_venue = Venue.objects.create(name="Hall B", capacity=10)
        self.event = Event.objects.create(
            title="Concert",
            venue=self.venue,
            start_time=timezone.now() + timedelta(days=7)
        )
        self.seat = Seat.objects.create(venue=self.venue, seat_number="A1")
        self.other_seat = Seat.objects.create(venue=self.other_venue, seat_number="B1")
        self.url = "/api/reservations/"

    def test_unauthenticated_user_cannot_reserve(self):
        response = self.client.post(self.url, {"event": self.event.id, "seat": self.seat.id})
        self.assertEqual(response.status_code, 401)

    def test_authenticated_user_can_reserve(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(self.url, {"event": self.event.id, "seat": self.seat.id})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Reservation.objects.count(), 1)
        self.assertEqual(response.data["status"], Status.PENDING)

    def test_cannot_reserve_seat_from_different_venue(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(
            self.url,
            {"event": self.event.id, "seat": self.other_seat.id}
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Reservation.objects.count(), 0)

    def test_cannot_reserve_same_seat_twice(self):
        self.client.force_authenticate(user=self.user)
        data = {"event": self.event.id, "seat": self.seat.id}

        first = self.client.post(self.url, data)
        second = self.client.post(self.url, data)

        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 400)
        self.assertEqual(Reservation.objects.count(), 1)

    def test_expired_pending_reservation_does_not_block_seat(self):
        other_user = User.objects.create_user(username="sara", password="pass12345")
        Reservation.objects.create(
                user=other_user,
                event=self.event,
                seat=self.seat,
                status=Status.PENDING,
                expires_at=timezone.now() - timedelta(minutes=10),
        )

        self.client.force_authenticate(user=self.user)
        response = self.client.post(self.url, {"event": self.event.id, "seat": self.seat.id})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Reservation.objects.count(), 2)

    def test_active_pending_reservation_blocks_seat(self):
        other_user = User.objects.create_user(username="sara", password="pass12345")
        Reservation.objects.create(
            user=other_user,
            event=self.event,
            seat=self.seat,
            status=Status.PENDING,
            expires_at=timezone.now() + timedelta(minutes=10),
        )

        self.client.force_authenticate(user=self.user)
        response = self.client.post(self.url, {"event": self.event.id, "seat": self.seat.id})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Reservation.objects.count(), 1)

class ListEndpointTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="ali", password="password123")
        self.venue = Venue.objects.create(name="Hall A", capacity=100)
        self.event = Event.objects.create(
            title="Concert",
            venue=self.venue,
            start_time=timezone.now() + timedelta(days=7),
        )
        self.seat = Seat.objects.create(venue=self.venue, seat_number="A1")

    def test_venue_list_is_public(self):
        response = self.client.get("/api/venues/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["name"], "Hall A")

    def test_event_list_is_public(self):
        response = self.client.get("/api/events/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["title"], "Concert")

    def test_seat_list_is_public(self):
        response = self.client.get("/api/seats/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["seat_number"], "A1")

    def test_regular_user_cannot_create_venue(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post("/api/venues/", {"name": "Hall B", "capacity": 50})
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Venue.objects.count(), 1)

    def test_anonymous_user_cannot_create_venue(self):
        response = self.client.post("/api/venues/", {"name": "Hall B", "capacity": 50})
        self.assertEqual(response.status_code, 401)
        self.assertEqual(Venue.objects.count(), 1)

class ConcurrentReservationTests(TransactionTestCase):
    def setUp(self):
        self.venue = Venue.objects.create(name="Hall A", capacity=10)
        self.event = Event.objects.create(
            title="Concert",
            venue=self.venue,
            start_time=timezone.now() + timedelta(days=7)
        )
        self.seat = Seat.objects.create(venue=self.venue, seat_number="A1")
        self.users = [
            User.objects.create_user(username=f"user{i}", password="password123") for i in range(8)
        ]

    def test_same_seat_cannot_be_reserved_twice_concurrently(self):
        barrier = threading.Barrier(len(self.users))
        results = []

        def reserve(user):
            try:
                client = APIClient()
                client.force_authenticate(user=user)
                barrier.wait()
                response = client.post(
                    "/api/reservations/",
                    {"event": self.event.id, "seat": self.seat.id}
                )
                results.append(response.status_code)
            finally:
                connection.close()

        threads = [threading.Thread(target=reserve, args=(user,)) for user in self.users]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

        self.assertEqual(results.count(201), 1)
        self.assertEqual(Reservation.objects.count(), 1)