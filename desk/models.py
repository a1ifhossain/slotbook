from django.db import models


class Advisor(models.Model):
    name = models.CharField(max_length=100, unique=True)
    specialty = models.CharField(max_length=100)


class Slot(models.Model):
    advisor = models.ForeignKey(Advisor, on_delete=models.PROTECT)
    starts_at = models.DateTimeField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["advisor", "starts_at"], name="unique_advisor_time")]


class Booking(models.Model):
    slot = models.ForeignKey(Slot, on_delete=models.PROTECT, related_name="bookings")
    guest = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    cancelled_at = models.DateTimeField(null=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["slot"], condition=models.Q(cancelled_at=None), name="one_active_booking")]
