from django import forms
from django.contrib.auth import get_user_model

from .models import ResidentProfile, Visit

User = get_user_model()


class VisitRequestForm(forms.ModelForm):
    class Meta:
        model = Visit
        fields = (
            'visitor_name',
            'visitor_phone',
            'visitor_id_reference',
            'resident',
            'purpose',
            'expected_at',
        )
        widgets = {
            'expected_at': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'purpose': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['resident'].queryset = User.objects.filter(
            is_active=True,
            resident_profile__role=ResidentProfile.Role.RESIDENT,
        ).order_by('last_name', 'first_name', 'username')
        self.fields['resident'].label_from_instance = self._resident_label

    @staticmethod
    def _resident_label(user):
        profile = user.resident_profile
        name = user.get_full_name() or user.username
        return f'{name} — Unit {profile.unit_number or "not set"}'


class SearchForm(forms.Form):
    q = forms.CharField(required=False, label='Visitor or resident')
    unit = forms.CharField(required=False)
    status = forms.ChoiceField(
        required=False,
        choices=[('', 'Any status'), *Visit.Status.choices],
    )
    from_date = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    to_date = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))

    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get('from_date')
        end = cleaned_data.get('to_date')
        if start and end and start > end:
            self.add_error('to_date', 'End date must be on or after start date.')
        return cleaned_data
