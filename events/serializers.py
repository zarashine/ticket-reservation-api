from django.utils import timezone

from django.db.models import Q
from rest_framework import serializers
from .models import Reservation, Status, Venue, Event, Seat
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

User = get_user_model()

class VenueSerializer(serializers.ModelSerializer):
    class Meta:
        model = Venue
        fields = ["id", "name", "capacity"]

class EventSerializer(serializers.ModelSerializer):
    venue = VenueSerializer(read_only=True)

    class Meta:
        model = Event
        fields = ["id", "name", "date", "venue"]

class SeatSerializer(serializers.ModelSerializer):
    # event = EventSerializer(read_only=True)

    class Meta:
        model = Seat
        fields = ["id", "seat_number", "is_reserved", "event"]

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

class ReserveSeatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = ["id", "event", "seat", "status", "created_at", "expires_at"]
        read_only_fields = ["status", "created_at", "expires_at"]

    def validate(self, attrs):
        event = attrs["event"]
        seat = attrs["seat"]

        if seat.venue_id != event.venue_id:
            raise serializers.ValidationError("The selected seat does not belong to the specified event.")

        already_reserved = Reservation.objects.filter(
            Q(status=Status.CONFIRMED)
            | Q(status=Status.PENDING, expires_at__gt=timezone.now()),
            event=event,
            seat=seat,
        ).exists()

        if already_reserved:
            raise serializers.ValidationError("The selected seat is already reserved.")

        return attrs
