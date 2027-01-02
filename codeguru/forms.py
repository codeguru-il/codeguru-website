from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from .models import Center, CgGroup, Profile

TEXT_INPUT = {"class": "input"}


class NewUserForm(UserCreationForm):
    email = forms.EmailField(required=True, label=_("Email"), widget=forms.EmailInput(attrs={"autocomplete": "email"}))
    first_name = forms.CharField(
        required=True,
        label=_("First Name"),
        max_length=150,
        widget=forms.TextInput(attrs={"autocomplete": "given-name"}),
    )
    last_name = forms.CharField(
        required=True,
        label=_("Last Name"),
        max_length=150,
        widget=forms.TextInput(attrs={"autocomplete": "family-name"}),
    )
    phone = forms.CharField(
        required=True,
        max_length=10,
        min_length=10,
        label=_("Phone Number"),
        help_text=_("10 digits, for example 0501234567."),
        widget=forms.TextInput(attrs={"inputmode": "numeric", "autocomplete": "tel"}),
    )

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "phone", "email", "password1", "password2")

    def clean_username(self):
        username = self.cleaned_data["username"]
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError(_("This username is already taken."))
        return username

    def clean_email(self):
        email = self.cleaned_data["email"]
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError(_("An account with this email already exists."))
        return email

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        if not phone.isdigit():
            raise ValidationError(_("Phone number may only contain digits."))
        return phone

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]

        if commit:
            user.save()
            profile, _created = Profile.objects.get_or_create(user=user)
            profile.phone = self.cleaned_data["phone"]
            profile.save(update_fields=["phone"])

        return user


class NewCenterForm(forms.ModelForm):
    name = forms.CharField(max_length=50, required=True, label=_("Name"))
    ticker = forms.CharField(max_length=3, min_length=3, required=True, label=_("Ticker"))

    class Meta:
        model = Center
        fields = ("name", "ticker")

    def clean_ticker(self):
        ticker = self.cleaned_data["ticker"].strip()
        if not (len(ticker) == 3 and ticker.isalpha() and ticker.isascii()):
            raise ValidationError(_("The ticker must be exactly 3 English letters, for example GSA."))
        return ticker.upper()


class NewGroupForm(forms.ModelForm):
    class Meta:
        model = CgGroup
        fields = ("name", "center", "competition")
        help_texts = {
            "name": _("English letters, digits and underscores only."),
            "center": _("Your school or program. Missing? Add a new center first."),
            "competition": _("The competition you registered to."),
        }
        labels = {
            "name": _("Group name"),
            "center": _("Center"),
            "competition": _("Competition"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["center"].empty_label = _("Choose a center")
        self.fields["competition"].empty_label = _("Choose a competition")
        self.fields["name"].widget.attrs.update({"autocomplete": "off", "maxlength": 30})

    def clean_name(self):
        name = self.cleaned_data["name"]
        if CgGroup.objects.filter(name__iexact=name).exists():
            raise ValidationError(_("Group already exists. Try choosing another name."))
        return name
