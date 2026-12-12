from django import forms

from .models import Operation


class OperationForm(forms.ModelForm):
    class Meta:
        model = Operation
        fields = ["name", "operation_type", "description",
                  "operation_date", "notes"]
        widgets = {
            "operation_date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 3}),
            "notes": forms.Textarea(attrs={"rows": 2}),
        }
