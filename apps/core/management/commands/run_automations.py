"""Redis-free fallback: does the work of Celery worker + Beat in one process."""
import logging
import time

from django.core.management.base import BaseCommand
from django.db import close_old_connections

from apps.attendance.services import sweep
from apps.core.automations import run_daily
from apps.sheets.services import flush
from apps.whatsapp.services import process_queue


class Command(BaseCommand):
    help = "Run due checkouts, reminders and Google Sheets sync (once, or forever with --loop)."

    def add_arguments(self, parser):
        parser.add_argument("--loop", action="store_true")
        parser.add_argument("--interval", type=int, default=20)

    def handle(self, *args, **options):
        from django.utils import timezone

        last_daily = None
        while True:
            close_old_connections()
            now = timezone.localtime()
            jobs = [sweep, process_queue, flush]
            if 9 <= now.hour <= 20 and last_daily != (now.date(), now.hour):
                jobs.insert(0, run_daily)
                last_daily = (now.date(), now.hour)
            for job in jobs:
                try:
                    job()
                except Exception:
                    logging.getLogger(__name__).exception("Automation job %s failed", job.__name__)
            if not options["loop"]:
                break
            time.sleep(options["interval"])
