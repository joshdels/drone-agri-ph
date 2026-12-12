from django import forms

from .models import Flight


class FlightForm(forms.ModelForm):
    class Meta:
        model = Flight
        fields = ["name", "flight_date", "drone_model", "flight_altitude",
                  "sensor_type", "notes"]
        widgets = {
            "flight_date": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 2}),
        }
