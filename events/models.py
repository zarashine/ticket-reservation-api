from django.db import models
from django.conf import settings

# Create your models here.
class Venue(models.Model):
    name = models.CharField(max_length=100)
    capacity = models.PositiveIntegerField()

    def __str__(self):
        return self.name

class Event(models.Model):
    title = models.CharField(max_length=100)
    venue = models.ForeignKey(Venue, on_delete=models.CASCADE)
    start_time = models.DateTimeField()

    def __str__(self):
        return self.title

class Seat(models.Model):
    venue = models.ForeignKey(Venue, on_delete=models.CASCADE)
    seat_number = models.CharField(max_length=10)
    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["venue", "seat_number"], name="unique_seat_per_venue"),
        ]

    def __str__(self):
        return f"{self.venue.name} - Seat {self.seat_number}"

class Status(models.TextChoices):
    PENDING = "PENDING", "Pending"
    CONFIRMED = "CONFIRMED", "Confirmed"
    EXPIRED = "EXPIRED", "Expired"
    CANCELLED = "CANCELLED", "Cancelled"

class Reservation(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    event = models.ForeignKey(Event, on_delete=models.PROTECT)
    seat = models.ForeignKey(Seat, on_delete=models.PROTECT)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Reservation {self.id} for {self.user} - {self.status}"
