from django import forms

from .models import Farm


class FarmForm(forms.ModelForm):
    # Boundary is uploaded as a file and parsed server-side; the geometry
    # field itself is not edited directly in the form.
    boundary_file = forms.FileField(
        required=False,
        help_text="Optional GeoJSON, KML or zipped shapefile.",
    )

    class Meta:
        model = Farm
        fields = ["name", "owner_name", "location", "description", "crop_type"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
        }
