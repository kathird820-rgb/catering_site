from datetime import date
from django import forms
from .models import Booking, Review


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["name", "phone", "email", "event_type", "event_date", "guests", "package", "message"]
        widgets = {
            "event_date": forms.DateInput(attrs={"type": "date"}),
            "message": forms.Textarea(attrs={"rows": 3}),
        }

    def clean_event_date(self):
        d = self.cleaned_data["event_date"]
        if d <= date.today():
            raise forms.ValidationError("Choose a date after today.")
        return d

    def clean(self):
        data = super().clean()
        pkg, guests = data.get("package"), data.get("guests")
        if pkg and guests and guests < pkg.min_guests:
            self.add_error("guests", f"{pkg.name} needs at least {pkg.min_guests} guests.")
        return data


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["name", "event_type", "rating", "comment"]