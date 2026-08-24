from django import forms
from django.conf import settings
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Profile


class SignupForm(UserCreationForm):
    email = forms.EmailField(required=True)
    hebrew_name = forms.CharField(
        max_length=120,
        label="Your Hebrew name",
        help_text="e.g. משה בן שרה. This is the only thing others ever see.",
        widget=forms.TextInput(attrs={"dir": "rtl", "lang": "he"}),
    )
    access_code = forms.CharField(
        required=False,
        label="Invite code",
        help_text="Enter the code you were given to join this test.",
    )
    consent = forms.BooleanField(
        required=True,
        label="I understand and agree",
        help_text=(
            "I understand OtoDavar stores my Hebrew name and my stated need in order "
            "to match me with others for tefillah, and that my Hebrew name may be "
            "shown to others who share the same need. I consent to this."
        ),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show/require the invite code when one is configured.
        if not settings.OTODAVAR_SIGNUP_CODE:
            self.fields.pop("access_code")

    def clean_access_code(self):
        expected = settings.OTODAVAR_SIGNUP_CODE
        provided = self.cleaned_data.get("access_code", "").strip()
        if expected and provided != expected:
            raise forms.ValidationError("That invite code isn’t right.")
        return provided

    class Meta:
        model = User
        fields = ("username", "email")

    def clean_email(self):
        email = self.cleaned_data["email"]
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean_hebrew_name(self):
        name = self.cleaned_data["hebrew_name"].strip()
        if not name:
            raise forms.ValidationError("Please enter a Hebrew name.")
        return name

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
            Profile.objects.create(
                user=user, hebrew_name=self.cleaned_data["hebrew_name"]
            )
        return user
