from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Profile


class SignupForm(UserCreationForm):
    email = forms.EmailField(required=True)
    hebrew_name = forms.CharField(
        max_length=120,
        label="Your Hebrew name",
        help_text=(
            "For davening, the custom is usually [name] בן/בת [mother’s name] — "
            "especially for a refuah (e.g. משה בן שרה). Enter it the way your "
            "family does; if unsure, ask your rav. This is the only thing others ever see."
        ),
        widget=forms.TextInput(attrs={"dir": "rtl", "lang": "he"}),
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
