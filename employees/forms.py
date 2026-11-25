
from django import forms
from .models import EmployeeProfile,EmployeeFeedback

from decimal import Decimal
from django import forms
from django.utils import timezone


class EmployeeProfileForm(forms.ModelForm):

    class Meta:
        model = EmployeeProfile

        fields = [
            "employee_id",
            "department",
            "job_role",
            "joining_date",
            "experience_years",
            "job_level",
            "age",
            "monthly_income",
            "years_at_company",
            "overtime",
        ]

        widgets = {
            "joining_date": forms.DateInput(
                attrs={"type": "date"}
            ),
            "age": forms.NumberInput(
                attrs={"min": 18, "max": 100}
            ),
            "monthly_income": forms.NumberInput(
                attrs={"min": 0, "step": "0.01"}
            ),
            "years_at_company": forms.NumberInput(
                attrs={"min": 0, "step": "0.1"}
            ),
            "experience_years": forms.NumberInput(
                attrs={"min": 0, "step": "0.1"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        required_fields = [
            "age",
            "monthly_income",
            "years_at_company",
            "overtime",
        ]

        for field in required_fields:
            self.fields[field].required = True

        # Prevent future joining dates in the date picker
        self.fields["joining_date"].widget.attrs["max"] = (
            timezone.localdate().isoformat()
        )

    def clean(self):
        cleaned_data = super().clean()

        joining_date = cleaned_data.get("joining_date")
        experience = cleaned_data.get("experience_years")
        years_at_company = cleaned_data.get("years_at_company")

        today = timezone.localdate()

        # 1. Joining date validation
        if joining_date and joining_date > today:
            self.add_error(
                "joining_date",
                "Joining date cannot be in the future."
            )

        # 2. Experience cannot be negative
        if experience is not None and experience < 0:
            self.add_error(
                "experience_years",
                "Experience cannot be negative."
            )

        # 3. Years at company cannot be negative
        if years_at_company is not None and years_at_company < 0:
            self.add_error(
                "years_at_company",
                "Years at company cannot be negative."
            )

        if joining_date and joining_date <= today and years_at_company is not None:

            # Calculate time spent in the current company
            days_worked = (today - joining_date).days

            maximum_years = (
                Decimal(days_worked) / Decimal("365.25")
            ) + Decimal("0.05")

            company_years = Decimal(str(years_at_company))

            # 4. Cannot exceed actual time at the company
            if company_years > maximum_years:
                self.add_error(
                    "years_at_company",
                    "Years at company cannot exceed the time since joining date."
                )

        # 5. Years at company cannot exceed total experience
        if (
            experience is not None
            and years_at_company is not None
            and experience >= 0
            and years_at_company > experience
        ):
            self.add_error(
                "years_at_company",
                "Years at company cannot exceed total work experience."
            )

        return cleaned_data


class EmployeeFeedbackForm(forms.ModelForm):

    class Meta:
        model = EmployeeFeedback

        fields = [
            'category',
            'subcategory',
            'feedback_title',
            'description',
            'severity',
            'support_required',
            'anonymous',
        ]

        widgets = {
            'category': forms.Select(
                attrs={'class': 'form-control'}
            ),

            'subcategory': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'e.g. Heavy workload'
                }
            ),

            'feedback_title': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Enter feedback title'
                }
            ),

            'description': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                    'placeholder': 'Describe your concern...'
                }
            ),

            'severity': forms.Select(
                attrs={'class': 'form-control'}
            ),

            'support_required': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 3,
                    'placeholder': 'What support do you need?'
                }
            ),
        }

from django import forms
from .models import EmployeeFeedback


class ManagerFeedbackForm(forms.ModelForm):

    class Meta:
        model = EmployeeFeedback
        fields = ['status', 'manager_response']

        widgets = {
            'status': forms.Select(
                attrs={'class': 'form-control'}
            ),
            'manager_response': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                    'placeholder': 'Enter your response to the employee'
                }
            ),
        }

from django import forms
from .models import ManagerAction


class ManagerActionForm(forms.ModelForm):

    class Meta:
        model = ManagerAction
        fields = [
            'action_type',
            'action_description',
            'priority',
            'action_status',
            'follow_up_date',
        ]

        widgets = {
            'action_type': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'e.g. Workload review'
                }
            ),
            'action_description': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                    'placeholder': 'Describe the support action'
                }
            ),
            'follow_up_date': forms.DateInput(
                attrs={
                    'class': 'form-control',
                    'type': 'date'
                }
            ),
        }


class AttritionPredictionForm(forms.Form):
    age = forms.IntegerField(
        min_value=18,
        max_value=100,
        label="Employee Age"
    )

    monthly_income = forms.IntegerField(
        min_value=0,
        label="Monthly Income"
    )

    job_level = forms.ChoiceField(
        choices=[
            (1, "Level 1"),
            (2, "Level 2"),
            (3, "Level 3"),
            (4, "Level 4"),
            (5, "Level 5"),
        ],
        label="Job Level"
    )

    years_at_company = forms.IntegerField(
        min_value=0,
        max_value=60,
        label="Years at Company"
    )

    overtime = forms.ChoiceField(
        choices=[
            ("Yes", "Yes"),
            ("No", "No"),
        ],
        label="Overtime"
    )
