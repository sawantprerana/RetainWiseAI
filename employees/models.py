from django.db import models
from django.contrib.auth.models import User

class EmployeeProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )
    employee_id = models.CharField(
        max_length=20,
        unique=True
    )
    age = models.PositiveSmallIntegerField(
        null=True,
        blank=True
    )

    monthly_income = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    years_at_company = models.FloatField(
        null=True,
        blank=True
    )
    overtime = models.CharField(
    max_length=3,
    choices=[
        ("Yes", "Yes"),
        ("No", "No"),
    ],
    null=True,
    blank=True
    )

    department = models.CharField(max_length=100)
    job_role = models.CharField(max_length=100)
    joining_date = models.DateField()
    experience_years = models.FloatField(default=0)
    job_level = models.CharField(max_length=50)

    def __str__(self):
        return self.employee_id


class EmployeeFeedback(models.Model):

    CATEGORY_CHOICES = [
        ('Professional', 'Professional'),
        ('Personal', 'Personal'),
        ('Workplace', 'Workplace'),
        ('Career Growth', 'Career Growth'),
        ('Other', 'Other'),
    ]

    SEVERITY_CHOICES = [
        ('Low', 'Low'),
        ('Medium', 'Medium'),
        ('High', 'High'),
    ]

    STATUS_CHOICES = [
        ('Submitted', 'Submitted'),
        ('Under Review', 'Under Review'),
        ('Resolved', 'Resolved'),
    ]

    employee = models.ForeignKey(
        EmployeeProfile,
        on_delete=models.CASCADE,
        related_name='feedbacks'
    )
    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES
    )
    subcategory = models.CharField(max_length=100)
    feedback_title = models.CharField(max_length=200)
    description = models.TextField()
    severity = models.CharField(
        max_length=10,
        choices=SEVERITY_CHOICES,
        default='Medium'
    )
    support_required = models.TextField()
    anonymous = models.BooleanField(default=False)
    submitted_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Submitted'
    )
    manager_response = models.TextField(blank=True)
    resolution_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.feedback_title



class EmployeeSurvey(models.Model):
    employee = models.ForeignKey(
        EmployeeProfile,
        on_delete=models.CASCADE,
        related_name='surveys'
    )

    job_satisfaction = models.IntegerField()
    work_life_balance = models.IntegerField()
    manager_support = models.IntegerField()
    career_growth_satisfaction = models.IntegerField()
    workload_satisfaction = models.IntegerField()
    intention_to_stay = models.IntegerField()

    survey_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Survey - {self.employee.employee_id}"

class AttritionPrediction(models.Model):
    employee = models.ForeignKey(
        EmployeeProfile,
        on_delete=models.CASCADE,
        related_name='predictions'
    )

    model_version = models.CharField(max_length=50)
    predicted_probability = models.FloatField()
    risk_category = models.CharField(max_length=20)
    main_contributing_factors = models.TextField(blank=True)

    prediction_date = models.DateTimeField(auto_now_add=True)
    actual_outcome = models.CharField(
        max_length=10,
        blank=True,
        choices=[
            ('Yes', 'Left'),
            ('No', 'Stayed'),
        ]
    )

    def __str__(self):
        return f"{self.employee.employee_id} - {self.risk_category}"

class ManagerAction(models.Model):
    feedback = models.ForeignKey(
        EmployeeFeedback,
        on_delete=models.CASCADE,
        related_name='manager_actions'
    )

    action_type = models.CharField(max_length=100)
    action_description = models.TextField()

    priority = models.CharField(
        max_length=10,
        choices=[
            ('Low', 'Low'),
            ('Medium', 'Medium'),
            ('High', 'High'),
        ],
        default='Medium'
    )

    action_status = models.CharField(
        max_length=20,
        choices=[
            ('Pending', 'Pending'),
            ('In Progress', 'In Progress'),
            ('Completed', 'Completed'),
        ],
        default='Pending'
    )

    follow_up_date = models.DateField(null=True, blank=True)
    created_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.action_type

