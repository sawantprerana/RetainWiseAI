
from django.contrib import admin
from .models import EmployeeProfile, EmployeeFeedback,EmployeeSurvey, AttritionPrediction, ManagerAction


@admin.register(EmployeeProfile)
class EmployeeProfileAdmin(admin.ModelAdmin):
    list_display = (
        'employee_id',
        'department',
        'job_role',
        'job_level',
    )

    search_fields = ('employee_id', 'department', 'job_role')


@admin.register(EmployeeFeedback)
class EmployeeFeedbackAdmin(admin.ModelAdmin):
    list_display = (
        'feedback_title',
        'employee',
        'category',
        'severity',
        'status',
        'submitted_date',
    )

    list_filter = ('category', 'severity', 'status')
    search_fields = ('feedback_title', 'description')


admin.site.register(EmployeeSurvey)
admin.site.register(AttritionPrediction)
admin.site.register(ManagerAction)
