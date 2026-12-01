from django.contrib import admin

from events.models import Event, Reservation, Seat, Venue

# Register your models here.
admin.site.register(Venue)
admin.site.register(Event)
admin.site.register(Seat)
admin.site.register(Reservation)
