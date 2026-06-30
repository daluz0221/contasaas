from django import forms  # cambios fase 2

from .models import Lead  # cambios fase 2


class LeadForm(forms.ModelForm):  # cambios fase 2
    website = forms.CharField(required=False, widget=forms.HiddenInput)  # cambios fase 2

    class Meta:  # cambios fase 2
        model = Lead  # cambios fase 2
        fields = ["name", "email", "phone", "message", "consent"]  # cambios fase 2

    def clean_website(self):  # cambios fase 2
        value = self.cleaned_data.get("website")  # cambios fase 2
        if value:  # cambios fase 2
            raise forms.ValidationError("Solicitud invalida.")  # cambios fase 2
        return value  # cambios fase 2
