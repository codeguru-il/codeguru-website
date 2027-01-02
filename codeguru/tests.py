from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Center, CgGroup, Competition, Invite, Profile


def make_user(username="player", phone="0501234567", email=None):
    user = User.objects.create_user(
        username=username,
        password="supersecret123",
        email=email or f"{username}@example.com",
    )
    profile = Profile.objects.get(user=user)
    profile.phone = phone
    profile.save()
    return user


class IndexTests(TestCase):
    def setUp(self):
        self.center = Center.objects.create(name="Gymnasia", ticker="GSA")
        self.group = CgGroup.objects.create(name="Hexellent", owner=make_user("owner"), center=self.center)

    def test_index_renders_for_anonymous(self):
        response = self.client.get(reverse("index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Hexellent")
        self.assertContains(response, "GSA")

    def test_index_renders_in_hebrew(self):
        response = self.client.get("/he/")
        self.assertEqual(response.status_code, 200)

    def test_index_counts_groups_and_users(self):
        response = self.client.get(reverse("index"))
        self.assertEqual(response.context["groups"].count(), 1)
        self.assertEqual(response.context["users"].count(), 1)


class GroupPageTests(TestCase):
    def setUp(self):
        self.center = Center.objects.create(name="Gymnasia", ticker="GSA")
        self.competition = Competition.objects.create(name="CGX 2027")
        self.user = make_user("owner")
        self.group = CgGroup.objects.create(name="Hexellent", owner=self.user, center=self.center)
        self.user.profile.group = self.group
        self.user.profile.save()

    def test_anonymous_group_index_redirects_to_login(self):
        response = self.client.get(reverse("group"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response["Location"])

    def test_group_detail_is_public(self):
        response = self.client.get(reverse("group", args=[self.group.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Hexellent")

    def test_missing_group_returns_404(self):
        response = self.client.get(reverse("group", args=[9999]))
        self.assertEqual(response.status_code, 404)

    def test_group_index_redirects_member_to_their_group(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("group"))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("group", args=[self.group.id]))

    def test_create_group_sets_owner_and_profile(self):
        newcomer = make_user("newcomer")
        self.client.force_login(newcomer)
        response = self.client.post(
            reverse("group"),
            {"name": "NewTeam", "center": self.center.id, "competition": self.competition.id},
        )
        self.assertEqual(response.status_code, 302)
        group = CgGroup.objects.get(name="NewTeam")
        self.assertEqual(group.owner, newcomer)
        newcomer.profile.refresh_from_db()
        self.assertEqual(newcomer.profile.group, group)

    def test_group_name_with_spaces_is_rejected(self):
        newcomer = make_user("newcomer2")
        self.client.force_login(newcomer)
        response = self.client.post(
            reverse("group"),
            {"name": "bad name", "center": self.center.id, "competition": self.competition.id},
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(CgGroup.objects.filter(name="bad name").exists())

    def test_duplicate_group_name_is_rejected(self):
        newcomer = make_user("newcomer3")
        self.client.force_login(newcomer)
        response = self.client.post(
            reverse("group"),
            {"name": "Hexellent", "center": self.center.id, "competition": self.competition.id},
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(CgGroup.objects.filter(name="Hexellent").count(), 1)


class InviteTests(TestCase):
    def setUp(self):
        self.center = Center.objects.create(name="Gymnasia", ticker="GSA")
        self.owner = make_user("owner")
        self.group = CgGroup.objects.create(name="Hexellent", owner=self.owner, center=self.center)
        self.owner.profile.group = self.group
        self.owner.profile.save()

    def test_owner_can_create_invite(self):
        self.client.force_login(self.owner)
        response = self.client.post(reverse("invite_create"))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Invite.objects.filter(group=self.group).exists())

    def test_non_owner_cannot_create_invite(self):
        other = make_user("other")
        self.client.force_login(other)
        response = self.client.post(reverse("invite_create"))
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Invite.objects.filter(group=self.group).exists())

    def test_join_with_invite(self):
        invite = Invite.objects.create(group=self.group, code="abc123")
        joiner = make_user("joiner")
        self.client.force_login(joiner)
        response = self.client.get(reverse("invite", args=[invite.code]))
        self.assertEqual(response.status_code, 302)
        joiner.profile.refresh_from_db()
        self.assertEqual(joiner.profile.group, self.group)

    def test_invalid_invite_returns_404(self):
        joiner = make_user("joiner2")
        self.client.force_login(joiner)
        response = self.client.get(reverse("invite", args=["nope"]))
        self.assertEqual(response.status_code, 404)

    def test_group_cannot_exceed_three_members(self):
        invite = Invite.objects.create(group=self.group, code="abc123")
        for index in range(2):
            member = make_user(f"member{index}")
            member.profile.group = self.group
            member.profile.save()

        late = make_user("late")
        self.client.force_login(late)
        response = self.client.get(reverse("invite", args=[invite.code]))
        self.assertEqual(response.status_code, 409)
        late.profile.refresh_from_db()
        self.assertIsNone(late.profile.group)


class LeaveGroupTests(TestCase):
    def setUp(self):
        self.center = Center.objects.create(name="Gymnasia", ticker="GSA")
        self.owner = make_user("owner")
        self.group = CgGroup.objects.create(name="Hexellent", owner=self.owner, center=self.center)
        self.owner.profile.group = self.group
        self.owner.profile.save()

    def test_leave_requires_post(self):
        self.client.force_login(self.owner)
        response = self.client.get(reverse("leave_group"))
        self.assertEqual(response.status_code, 405)
        self.assertTrue(CgGroup.objects.filter(id=self.group.id).exists())

    def test_last_member_leaving_deletes_group(self):
        self.client.force_login(self.owner)
        response = self.client.post(reverse("leave_group"))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(CgGroup.objects.filter(id=self.group.id).exists())

    def test_owner_leaving_transfers_ownership(self):
        member = make_user("member")
        member.profile.group = self.group
        member.profile.save()

        self.client.force_login(self.owner)
        self.client.post(reverse("leave_group"))

        self.group.refresh_from_db()
        self.assertEqual(self.group.owner, member)


class AccountTests(TestCase):
    def test_register_creates_user_and_profile(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "newplayer",
                "first_name": "New",
                "last_name": "Player",
                "phone": "0501234567",
                "email": "new@example.com",
                "password1": "supersecret123",
                "password2": "supersecret123",
            },
        )
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username="newplayer")
        self.assertEqual(user.profile.phone, "0501234567")

    def test_register_rejects_duplicate_email(self):
        make_user("first", email="taken@example.com")
        response = self.client.post(
            reverse("register"),
            {
                "username": "second",
                "first_name": "Second",
                "last_name": "Player",
                "phone": "0501234567",
                "email": "taken@example.com",
                "password1": "supersecret123",
                "password2": "supersecret123",
            },
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(User.objects.filter(username="second").exists())

    def test_register_rejects_non_numeric_phone(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "third",
                "first_name": "Third",
                "last_name": "Player",
                "phone": "05abc",
                "email": "third@example.com",
                "password1": "supersecret123",
                "password2": "supersecret123",
            },
        )
        self.assertEqual(response.status_code, 400)

    def test_login_and_profile_page(self):
        user = make_user("someone")
        self.assertTrue(self.client.login(username="someone", password="supersecret123"))
        response = self.client.get(reverse("profile"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, user.username)

    def test_profile_requires_login(self):
        response = self.client.get(reverse("profile"))
        self.assertEqual(response.status_code, 302)

    def test_delete_profile_requires_post(self):
        user = make_user("doomed")
        self.client.force_login(user)
        response = self.client.get(reverse("delete_profile"))
        self.assertEqual(response.status_code, 405)
        self.assertTrue(User.objects.filter(username="doomed").exists())

    def test_delete_profile_removes_user(self):
        user = make_user("doomed2")
        self.client.force_login(user)
        response = self.client.post(reverse("delete_profile"))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(User.objects.filter(username="doomed2").exists())

    def test_superuser_gets_profile_automatically(self):
        admin = User.objects.create_superuser("admin", "admin@example.com", "supersecret123")
        self.assertTrue(Profile.objects.filter(user=admin).exists())


class LanguageTests(TestCase):
    def test_switch_to_hebrew_sets_cookie(self):
        response = self.client.post(reverse("set_language"), {"language": "he", "next": "/"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.cookies["django_language"].value, "he")

    def test_rejects_unknown_language(self):
        response = self.client.post(reverse("set_language"), {"language": "fr", "next": "/"})
        self.assertEqual(response.status_code, 400)

    def test_rejects_get(self):
        response = self.client.get(reverse("set_language"))
        self.assertEqual(response.status_code, 405)

    def test_blocks_open_redirect(self):
        response = self.client.post(reverse("set_language"), {"language": "en", "next": "https://evil.example/"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/")


class CenterTests(TestCase):
    def setUp(self):
        self.center = Center.objects.create(name="Gymnasia", ticker="GSA")
        self.user = make_user("owner")
        CgGroup.objects.create(name="Hexellent", owner=self.user, center=self.center)

    def test_center_page_lists_groups(self):
        response = self.client.get(reverse("center", args=["GSA"]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Hexellent")

    def test_center_page_is_case_insensitive(self):
        response = self.client.get(reverse("center", args=["gsa"]))
        self.assertEqual(response.status_code, 200)

    def test_unknown_center_returns_404(self):
        response = self.client.get(reverse("center", args=["XXX"]))
        self.assertEqual(response.status_code, 404)

    def test_short_ticker_returns_404(self):
        response = self.client.get(reverse("center", args=["GS"]))
        self.assertEqual(response.status_code, 404)

    def test_new_center_form_renders_fields(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("new_center"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="ticker"')
        self.assertContains(response, 'name="name"')

    def test_create_center(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("new_center"), {"name": "New School", "ticker": "nsc"})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Center.objects.filter(ticker="NSC").exists())

    def test_duplicate_ticker_is_rejected(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("new_center"), {"name": "Duplicate", "ticker": "GSA"})
        self.assertEqual(response.status_code, 400)

    def test_ticker_must_be_three_letters(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("new_center"), {"name": "Bad", "ticker": "AB1"})
        self.assertEqual(response.status_code, 400)
