import logging
import os

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import translation
from django.utils.crypto import get_random_string
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext
from django.views.decorators.http import require_POST

from website.settings import CAN_REGISTER

from .forms import NewCenterForm, NewGroupForm, NewUserForm
from .models import Center, CgGroup, Invite, Message, Profile

log = logging.getLogger(__name__)

MAX_GROUP_MEMBERS = 3


def profile_of(user):
    """Return the user's profile, or None for anonymous users / missing rows."""
    if not getattr(user, "is_authenticated", False):
        return None
    return Profile.objects.filter(user=user).select_related("group").first()


def error(request, msg, form=None, status=400):
    return render(
        request,
        "error.html",
        {"error_message": msg, "form": form},
        status=status,
    )


@login_required
def profile(request):
    return render(request, "profile.html")


@login_required
@require_POST
def delete_profile(request):
    user = request.user
    user.delete()
    messages.success(request, gettext("Your profile was deleted."))
    return redirect("index")


def group(request, id=None):
    current_profile = profile_of(request.user)

    if id is None:
        if current_profile is None:
            return redirect(f"{reverse('login')}?next={request.path}")
        if current_profile.group_id:
            return redirect("group", id=current_profile.group_id)

        if request.method == "POST":
            form = NewGroupForm(request.POST)
            if form.is_valid():
                new_group = CgGroup.objects.create(
                    name=form.cleaned_data["name"],
                    owner=request.user,
                    center=form.cleaned_data["center"],
                    competition=form.cleaned_data["competition"],
                )
                current_profile.group = new_group
                current_profile.save(update_fields=["group"])
                messages.success(request, gettext("Group created. Invite your teammates next."))
                return redirect("group", id=new_group.id)

            if CgGroup.objects.filter(name=request.POST.get("name", "")).exists():
                return error(request, gettext("Group already exists. Try choosing another name."))
            return render(
                request,
                "group.html",
                {"form": form, "CAN_REGISTER": CAN_REGISTER},
                status=400,
            )

        return render(request, "group.html", {"form": NewGroupForm(), "CAN_REGISTER": CAN_REGISTER})

    current_group = get_object_or_404(CgGroup.objects.select_related("center", "competition", "owner"), id=id)
    members = list(
        User.objects.filter(profile__group=current_group)
        .select_related("profile")
        .order_by("username")
    )
    # The owner is listed first.
    members.sort(key=lambda member: member != current_group.owner)

    try:
        invite = current_group.invite
        link_expired = invite.expired
    except Invite.DoesNotExist:
        link_expired = False

    return render(
        request,
        "group.html",
        {
            "form": NewGroupForm(),
            "CAN_REGISTER": CAN_REGISTER,
            "is_expired": link_expired,
            "group": current_group,
            "members": members,
            "is_in_group": bool(current_profile and current_profile.group_id == current_group.id),
        },
    )


def center(request, tkr: str):
    if len(tkr) != 3:
        return error(request, gettext("A center ticker must be exactly 3 characters."), status=404)
    current_center = Center.objects.filter(ticker=tkr.upper()).first()
    if current_center is None:
        return error(request, gettext("Center not found."), status=404)
    groups = CgGroup.objects.filter(center=current_center).select_related("center", "competition").order_by("name")
    return render(request, "center.html", {"center": current_center, "groups": groups})


@login_required
def new_center(request):
    if request.method == "POST":
        form = NewCenterForm(request.POST)
        if form.is_valid():
            ticker = form.cleaned_data["ticker"].upper()
            if Center.objects.filter(ticker=ticker).exists():
                return error(request, gettext("Center %(ticker)s already exists.") % {"ticker": ticker})
            Center.objects.create(name=form.cleaned_data["name"], ticker=ticker)
            messages.success(request, gettext("Center created."))
            return redirect("group")
        return render(request, "new_center.html", {"form": form}, status=400)

    return render(request, "new_center.html", {"form": NewCenterForm()})


def register(request):
    if request.user.is_authenticated:
        return redirect("profile")

    if request.method == "POST":
        registration_closed = not CAN_REGISTER or "BLOCK_REGISTRATION" in os.environ
        if registration_closed:
            return error(request, gettext("The registration for this year's competition has closed."), status=403)
        form = NewUserForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()
            except ValidationError as exc:
                return error(request, " ".join(exc.messages), status=400)
            login(request, user)
            messages.success(request, gettext("Welcome to the arena."))
            return redirect("group")
        return render(request, "registration/registration_form.html", {"form": form}, status=400)

    return render(request, "registration/registration_form.html", {"form": NewUserForm()})


@login_required
def invite(request, code):
    current_profile = profile_of(request.user)
    if current_profile.group_id:
        return error(request, gettext("You must leave your group first."))

    invite_obj = Invite.objects.select_related("group").filter(code=code).first()
    if invite_obj is None:
        return error(request, gettext("Invalid invite link."), status=404)
    if invite_obj.expired:
        return error(request, gettext("Invite expired."), status=410)
    if Profile.objects.filter(group=invite_obj.group).count() >= MAX_GROUP_MEMBERS:
        return error(request, gettext("Sorry, a group can have at most 3 members."), status=409)

    current_profile.group = invite_obj.group
    current_profile.save(update_fields=["group"])
    messages.success(request, gettext("You joined the group."))
    return redirect("group")


@login_required
@require_POST
def create_invite(request):
    current_profile = profile_of(request.user)
    if not current_profile.group_id:
        return error(request, gettext("You do not have a group."))
    if request.user != current_profile.group.owner:
        return error(request, gettext("Only a group owner can create an invite link."), status=403)

    Invite.objects.get_or_create(
        group=current_profile.group,
        defaults={"code": get_random_string(64)},
    )
    return redirect("group")


@login_required
@require_POST
def leave_group(request):
    current_profile = profile_of(request.user)
    if current_profile.group_id:
        current_group = current_profile.group
        remaining = Profile.objects.filter(group=current_group).exclude(pk=current_profile.pk)
        if not remaining.exists():
            current_group.delete()
        else:
            current_profile.group = None
            current_profile.save(update_fields=["group"])
            if request.user == current_group.owner:
                current_group.owner = remaining.order_by("pk").first().user
                current_group.save(update_fields=["owner"])
        messages.success(request, gettext("You left the group."))
    return redirect("group")


def set_lang(request):
    if request.method != "POST":
        return HttpResponse("Method Not Allowed", status=405)

    language = request.POST.get("language", "en-gb")
    if language == "en":
        language = "en-gb"
    if language not in ("en-gb", "he"):
        return HttpResponse("Bad request", status=400)

    translation.activate(language)

    next_uri = request.POST.get("next") or "/"
    if not url_has_allowed_host_and_scheme(
        next_uri,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        next_uri = "/"

    response = redirect(next_uri)
    response.set_cookie(settings.LANGUAGE_COOKIE_NAME, language)
    return response


def index(request):
    from war.models import Riddle, War  # local import keeps app loading order simple

    groups = CgGroup.objects.select_related("center", "competition").order_by("center__ticker", "name")
    active_challenges = sum(1 for challenge in list(War.objects.all()) + list(Riddle.objects.all()) if challenge.active)

    return render(
        request,
        "index.html",
        {
            "groups": groups,
            "board": list(Message.objects.order_by("-date")),
            "users": User.objects.all(),
            "active_challenges": active_challenges,
        },
    )
