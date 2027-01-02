import re

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils.crypto import get_random_string
from django.utils.translation import gettext_lazy as _


def validate_center(value):
    if len(value) == 3 and value.isalpha() and value.isascii():
        return value
    raise ValidationError(_("Center should be represented with 3 letters in english."))


def validate_length(number, length=10):
    if len(str(number)) != length:
        raise ValidationError("%s is not the correct length" % number)


def group_name_validator(name):
    expression = re.compile(r"^[a-zA-Z0-9_]+$")
    if not expression.match(name):
        # translating using "_()" https://docs.djangoproject.com/en/5.1/ref/forms/validation/#raising-validationerror
        raise ValidationError(
            _("Group name is invalid. Groups names may only include alphanumerical characters and underscores")
        )
    return name


class Competition(models.Model):
    """
    A CodeGuru competition.

    Examples: CGX 2024, CGX 2024 Young, CGX 2024.5
    """

    name = models.CharField(max_length=50, unique=True)
    survivor_signature_enabled = models.BooleanField(default=True)
    survivor_signature_gap = models.PositiveIntegerField(default=49)
    survivor_signature_offset = models.PositiveIntegerField(default=0)
    survivor_signature_value = models.PositiveIntegerField(
        validators=[MinValueValidator(0x00), MaxValueValidator(0xFF)], default=0x90
    )
    survivor_max_length = models.PositiveIntegerField(default=512)

    class Meta:
        ordering = ("name",)

    def __str__(self):
        return self.name


class Center(models.Model):
    name = models.CharField(max_length=50)
    ticker = models.CharField(max_length=3, unique=True, validators=[validate_center])

    class Meta:
        ordering = ("ticker",)

    def __str__(self) -> str:
        return f"{self.ticker} - {self.name}"

    def save(self, *args, **kwargs):
        self.ticker = self.ticker.upper()
        return super().save(*args, **kwargs)


class CgGroup(models.Model):
    name = models.CharField(max_length=30, unique=True, validators=[group_name_validator], verbose_name=_("Name"))
    owner = models.OneToOneField(User, on_delete=models.CASCADE)
    center = models.ForeignKey(Center, null=True, on_delete=models.CASCADE)
    competition = models.ForeignKey(Competition, null=True, on_delete=models.SET_NULL)

    class Meta:
        ordering = ("name",)

    def __str__(self):
        ticker = self.center.ticker if self.center else "---"
        return f"{ticker}_{self.name}"


class Invite(models.Model):
    group = models.OneToOneField(CgGroup, on_delete=models.CASCADE)
    code = models.CharField(max_length=64, unique=True, default=get_random_string(64))
    created = models.DateTimeField(auto_now_add=True)

    @property
    def expired(self):
        # Invite links stay valid for the whole competition; the group member cap
        # (3 members) is what actually closes a group.
        return False

    def __str__(self):
        return f"Invite to join {self.group}"


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    group = models.ForeignKey(CgGroup, null=True, on_delete=models.SET_NULL)
    score = models.IntegerField(default=0)
    phone = models.CharField(max_length=10, blank=True, validators=[validate_length], verbose_name=_("Phone Number"))

    def __str__(self):
        return f"Profile of {self.user.username}"


class Message(models.Model):
    title_he = models.CharField(max_length=255)
    title_en = models.CharField(max_length=255)

    description_he = models.TextField()
    description_en = models.TextField()

    date = models.DateField()

    class Meta:
        ordering = ("-date",)

    def __str__(self) -> str:
        return f"{self.title_en} ({self.date})"


@receiver(post_save, sender=User)
def ensure_profile(sender, instance, created, **kwargs):
    """Every user needs a profile row; pages assume `user.profile` exists."""
    if created:
        Profile.objects.get_or_create(user=instance)
