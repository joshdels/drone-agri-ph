from django import forms

from apps.flights.models import Flight

from .models import ProcessingJob


class ProcessingJobForm(forms.ModelForm):
    """Create a job from flights within a single operation.

    The operation is supplied by the view; flights are limited to that
    operation and the service layer re-validates the constraint.
    """

    flights = forms.ModelMultipleChoiceField(
        queryset=Flight.objects.none(),
        widget=forms.CheckboxSelectMultiple,
    )
    generate_dtm = forms.BooleanField(
        required=False,
        help_text="Also generate a Digital Terrain Model (slower).",
    )
    orthophoto_resolution = forms.FloatField(
        required=False, initial=5,
        help_text="Orthomosaic resolution in cm/pixel.",
    )

    class Meta:
        model = ProcessingJob
        fields = ["name", "flights"]

    def __init__(self, *args, operation=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.operation = operation
        if operation is not None:
            self.fields["flights"].queryset = (
                operation.flights.filter(images__isnull=False).distinct()
            )

    def clean_flights(self):
        flights = self.cleaned_data["flights"]
        if self.operation and flights.exclude(
            operation=self.operation
        ).exists():
            raise forms.ValidationError(
                "All flights must belong to this operation."
            )
        return flights

    def build_parameters(self):
        return {
            "dtm": bool(self.cleaned_data.get("generate_dtm")),
            "orthophoto-resolution": self.cleaned_data.get(
                "orthophoto_resolution"
            ) or 5,
        }
