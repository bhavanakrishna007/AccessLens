from django import forms
from .models import EmployeePermission
from datetime import date


class AssignPermissionForm(forms.ModelForm):

    class Meta:
        model = EmployeePermission

        fields = [
            'employee',
            'permission',
            'expiry_date'
        ]

        widgets = {
            'expiry_date': forms.DateInput(
                attrs={'type': 'date'}
            )
        }

    def clean_expiry_date(self):

        expiry = self.cleaned_data.get('expiry_date')

        if expiry and expiry < date.today():
            raise forms.ValidationError(
                "Expiry date cannot be in the past."
            )

        return expiry

class DataImportForm(forms.Form):

    IMPORT_CHOICES = [
        ('departments', 'Departments'),
        ('employees', 'Employees'),
        ('permissions', 'Permissions'),
        ('role_policies', 'Role Policies'),
        ('permission_assignments', 'Permission Assignments'),
        ('activity_logs', 'Activity Logs'),
    ]

    import_type = forms.ChoiceField(
        choices=IMPORT_CHOICES
    )

    csv_file = forms.FileField(
        widget=forms.ClearableFileInput(
            attrs={'accept': '.csv'}
        )
    )

    def clean_csv_file(self):

        file = self.cleaned_data['csv_file']

        if not file.name.lower().endswith('.csv'):
            raise forms.ValidationError(
                "Only CSV files are supported."
            )

        if file.size > 5 * 1024 * 1024:
            raise forms.ValidationError(
                "File size must not exceed 5 MB."
            )

        return file