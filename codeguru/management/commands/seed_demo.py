"""Seed local development data (demo only)."""

import datetime
import random

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from codeguru.models import Center, CgGroup, Competition, Message, Profile
from war.models import Riddle, War

CENTERS = [
    ("GSA", "גימנסיה הרצליה"),
    ("HRZ", "הכפר הירוק"),
    ("TOM", "תיכון בליך"),
    ("HDS", "תיכון חדש תל אביב"),
    ("SZR", "אוהל שם"),
    ("ORT", "אורט סינגאלובסקי"),
    ("WAN", "תיכון אלון"),
    ("OHS", "חטיבת הביניים אחד העם"),
]

GROUPS = [
    ("Hexellent", "GSA"),
    ("ShellPhantoms", "TOM"),
    ("GoldenRunners", "HRZ"),
    ("stack_attack", "TOM"),
    ("RootX", "HDS"),
    ("BitBenders", "HRZ"),
    ("TheGoat", "TOM"),
    ("Underflow", "GSA"),
    ("ByteReapers", "SZR"),
    ("OpcodeHunter", "ORT"),
    ("WAN_YSN", "WAN"),
    ("0xDEAD", "OHS"),
]


class Command(BaseCommand):
    help = "Create demo data for local development"

    def handle(self, *args, **options):
        if CgGroup.objects.exists():
            self.stdout.write("Data already present, skipping.")
            return

        competition = Competition.objects.create(name="CGX 2027")
        for ticker, name in CENTERS:
            Center.objects.create(ticker=ticker, name=name)

        for i, (name, ticker) in enumerate(GROUPS):
            center = Center.objects.get(ticker=ticker)
            user = User.objects.create_user(
                username=f"player{i + 1}",
                password="demo12345",
                email=f"player{i + 1}@example.com",
                first_name="Demo",
                last_name=f"Player{i + 1}",
            )
            Profile.objects.update_or_create(user=user, defaults={"phone": "0500000000"})
            group = CgGroup.objects.create(
                name=name, owner=user, center=center, competition=competition
            )
            profile = Profile.objects.get(user=user)
            profile.group = group
            profile.save()

        admin = User.objects.create_superuser("admin", "admin@example.com", "demo12345")
        Profile.objects.update_or_create(user=admin, defaults={"phone": "0500000001"})

        now = timezone.now()
        Message.objects.create(
            title_he="ברוכים הבאים!",
            title_en="Welcome!",
            description_he="ברוכים הבאים לאתר ההגשות של תחרות קודגורו אקסטרים! כאן מעלים את השורדים והפתרונות.",
            description_en="Welcome to the CodeGuru Xtreme submission site! This is where you upload your survivors and solutions.",
            date=now.date() - datetime.timedelta(days=20),
        )
        Message.objects.create(
            title_he="שלב ב׳ נפתח",
            title_en="Stage B is open",
            description_he="שלב ב׳ של התחרות פעיל עד יום חמישי. זכרו להעלות גם קובץ asm וגם קובץ bin.",
            description_en="Stage B is active until Thursday. Remember to upload both the asm and the bin file.",
            date=now.date() - datetime.timedelta(days=2),
        )

        riddle = Riddle.objects.create(
            title="פיצוח כתובת הזיכרון",
            description="קיבלתם קטע קוד אסמבלי. מצאו מה הערך הסופי ב־AX והסבירו את החישוב.",
            competition=competition,
            start_date=now - datetime.timedelta(days=1),
            end_date=now + datetime.timedelta(days=5),
        )
        war = War.objects.create(
            title="שורדים — שלב ב׳",
            description="העלו שני שורדים. כל שורד חייב להסתיים בחתימת הקוד שהוגדרה בתקנון.",
            competition=competition,
            start_date=now - datetime.timedelta(days=1),
            end_date=now + datetime.timedelta(days=5),
            amount_of_survivors=2,
        )
        War.objects.create(
            title="קרב אימון — זומבים",
            description="קרב אימון פתוח לכולם, ללא שיוך לתחרות.",
            competition=None,
            start_date=now - datetime.timedelta(days=10),
            end_date=now + datetime.timedelta(days=30),
            amount_of_survivors=1,
        )
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(GROUPS)} groups, 2 riddles/wars, {len(CENTERS)} centers"))
