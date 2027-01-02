import datetime

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from codeguru.models import Center, CgGroup, Competition, Profile


def make_user(username="player"):
    user = User.objects.create_user(username=username, password="supersecret123", email=f"{username}@example.com")
    profile = Profile.objects.get(user=user)
    profile.phone = "0501234567"
    profile.save()
    return user


class ChallengeAccessTests(TestCase):
    def setUp(self):
        from .models import Riddle, War

        self.center = Center.objects.create(name="Gymnasia", ticker="GSA")
        self.competition = Competition.objects.create(name="CGX 2027", survivor_signature_enabled=False)
        self.user = make_user("owner")
        self.group = CgGroup.objects.create(name="Hexellent", owner=self.user, center=self.center, competition=self.competition)
        self.user.profile.group = self.group
        self.user.profile.save()

        now = timezone.now()
        self.war = War.objects.create(
            title="Stage B",
            description="Upload two survivors.",
            competition=self.competition,
            start_date=now - datetime.timedelta(hours=1),
            end_date=now + datetime.timedelta(hours=5),
            amount_of_survivors=2,
        )
        self.riddle = Riddle.objects.create(
            title="Memory riddle",
            description="What is in AX?",
            competition=self.competition,
            start_date=now - datetime.timedelta(hours=1),
            end_date=now + datetime.timedelta(hours=5),
        )

    def test_challenges_require_login(self):
        response = self.client.get(reverse("challenges"))
        self.assertEqual(response.status_code, 302)

    def test_challenges_list_shows_war_and_riddle(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("challenges"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Stage B")
        self.assertContains(response, "Memory riddle")

    def test_war_page_renders_for_owner(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("war_page", args=[self.war.id]))
        self.assertEqual(response.status_code, 200)

    def test_practice_war_without_competition_renders(self):
        """Regression: a war that is not attached to a competition used to crash the page."""
        from .models import War

        practice = War.objects.create(
            title="Training war",
            description="Open practice",
            competition=None,
            start_date=timezone.now() - datetime.timedelta(hours=1),
            end_date=timezone.now() + datetime.timedelta(hours=5),
            amount_of_survivors=1,
        )
        self.client.force_login(self.user)
        response = self.client.get(reverse("war_page", args=[practice.id]))
        self.assertEqual(response.status_code, 200)

    def test_owner_upload_creates_survivors(self):
        from .models import Survivor

        self.client.force_login(self.user)
        response = self.client.post(
            reverse("war_page", args=[self.war.id]),
            {
                "asm_1": SimpleUploadedFile("s1.asm", b"mov ax, 0", content_type="text/plain"),
                "bin_1": SimpleUploadedFile("s1.bin", b"\x90\x90\x90", content_type="application/octet-stream"),
                "asm_2": SimpleUploadedFile("s2.asm", b"mov bx, 0", content_type="text/plain"),
                "bin_2": SimpleUploadedFile("s2.bin", b"\x90\x90\x90", content_type="application/octet-stream"),
            },
        )
        self.assertIn(response.status_code, (200, 302))
        self.assertEqual(Survivor.objects.filter(war=self.war, group=self.group).count(), 2)

    def test_inactive_war_rejects_upload(self):
        from .models import Survivor

        self.war.end_date = timezone.now() - datetime.timedelta(minutes=1)
        self.war.save()

        self.client.force_login(self.user)
        response = self.client.post(
            reverse("war_page", args=[self.war.id]),
            {
                "asm_1": SimpleUploadedFile("s1.asm", b"mov ax, 0"),
                "bin_1": SimpleUploadedFile("s1.bin", b"\x90\x90\x90"),
            },
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Survivor.objects.filter(war=self.war).count(), 0)

    def test_upload_rejected_until_required_riddle_is_solved(self):
        from .models import Survivor

        self.war.required_riddles.add(self.riddle)
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("war_page", args=[self.war.id]),
            {
                "asm_1": SimpleUploadedFile("s1.asm", b"mov ax, 0"),
                "bin_1": SimpleUploadedFile("s1.bin", b"\x90\x90\x90"),
                "asm_2": SimpleUploadedFile("s2.asm", b"mov bx, 0"),
                "bin_2": SimpleUploadedFile("s2.bin", b"\x90\x90\x90"),
            },
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Survivor.objects.filter(war=self.war).count(), 0)

    def test_riddle_page_renders_for_owner(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("riddle_page", args=[self.riddle.id]))
        self.assertEqual(response.status_code, 200)

    def test_riddle_upload_stores_solution(self):
        from .models import RiddleSolution

        self.client.force_login(self.user)
        response = self.client.post(
            reverse("riddle_page", args=[self.riddle.id]),
            {"riddle_solution": SimpleUploadedFile("solution.zip", b"PK\x03\x04fake", content_type="application/zip")},
        )
        self.assertIn(response.status_code, (200, 302))
        self.assertTrue(RiddleSolution.objects.filter(riddle=self.riddle, group=self.group).exists())

    def test_user_without_group_cannot_open_competition_war(self):
        other = make_user("other")
        self.client.force_login(other)
        response = self.client.get(reverse("war_page", args=[self.war.id]))
        self.assertEqual(response.status_code, 400)

    def test_group_from_another_competition_cannot_open_war(self):
        other_competition = Competition.objects.create(name="CGX 2026", survivor_signature_enabled=False)
        other = make_user("other2")
        group = CgGroup.objects.create(name="OtherTeam", owner=other, center=self.center, competition=other_competition)
        other.profile.group = group
        other.profile.save()
        self.client.force_login(other)
        response = self.client.get(reverse("war_page", args=[self.war.id]))
        self.assertEqual(response.status_code, 400)
