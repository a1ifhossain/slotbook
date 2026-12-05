from rest_framework import serializers


class BookingInput(serializers.Serializer):
    guest = serializers.CharField(max_length=100)
