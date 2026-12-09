from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Shift, Announcement, Profile

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(choices=Profile.ROLE_CHOICES, initial="volunteer")
    class Meta:
        model = User
        fields = ("username", "email", "role", "password1", "password2")

class ShiftForm(forms.ModelForm):
    start_at = forms.DateTimeField(input_formats=["%Y-%m-%dT%H:%M"], widget=forms.DateTimeInput(attrs={"type": "datetime-local"}))
    end_at = forms.DateTimeField(input_formats=["%Y-%m-%dT%H:%M"], widget=forms.DateTimeInput(attrs={"type": "datetime-local"}))
    class Meta:
        model = Shift
        fields = ["title", "description", "location", "start_at", "end_at", "capacity"]
    def clean(self):
        data = super().clean()
        if data.get("start_at") and data.get("end_at") and data["end_at"] <= data["start_at"]:
            self.add_error("end_at", "End time must be after start time.")
        return data

class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ["message"]
