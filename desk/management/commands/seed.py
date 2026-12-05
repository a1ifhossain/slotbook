from django.core.management.base import BaseCommand
from django.db import transaction
from datetime import datetime, time, timedelta
from django.utils import timezone
from desk.models import Advisor, Slot


class Command(BaseCommand):
    help = "Populate the local demo with repeatable sample data."

    @transaction.atomic
    def handle(self, *args, **options):
        tomorrow = timezone.localdate() + timedelta(days=1)
        for name, specialty in [("Nadia Rahman", "Portfolio review"), ("Rafi Hasan", "Interview practice")]:
            advisor, _ = Advisor.objects.get_or_create(name=name, defaults={"specialty": specialty})
            for day in range(3):
                for hour in [10, 14]:
                    start = datetime.combine(tomorrow + timedelta(days=day), time(hour))
                    Slot.objects.get_or_create(advisor=advisor, starts_at=timezone.make_aware(start))
