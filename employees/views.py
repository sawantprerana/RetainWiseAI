from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import (EmployeeProfile,EmployeeFeedback,AttritionPrediction,)


from .forms import EmployeeProfileForm,EmployeeFeedbackForm,AttritionPredictionForm
from .models import EmployeeProfile,EmployeeFeedback


from django.shortcuts import get_object_or_404
from .forms import ManagerFeedbackForm
from .models import ManagerAction
from .forms import ManagerActionForm
from django.contrib.auth import logout


from model_ml.predict_employee import predict_attrition


import pandas as pd
from django.shortcuts import render
from model_ml.prediction import load_model
from functools import wraps

from functools import wraps

MANAGER_USERNAME = "manager"
MANAGER_PASSWORD = "manager123"

def manager_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        if request.session.get('is_manager'):
            return view_func(request, *args, **kwargs)

        return redirect('login')

    return wrapper



def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Registration successful! Please log in.'
            )
            return redirect('login')

    else:
        form = UserCreationForm()

    return render(
        request,
        'employees/register.html',
        {'form': form}
    )

def login_view(request):

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        # Check fixed manager credentials
        if username == MANAGER_USERNAME and password == MANAGER_PASSWORD:

            logout(request)

            request.session['is_manager'] = True
            request.session['manager_username'] = username

            return redirect('manager_dashboard')

        # Normal employee login
        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None and not user.is_staff:

            request.session.pop('is_manager', None)
            request.session.pop('manager_username', None)

            login(request, user)

            profile_exists = EmployeeProfile.objects.filter(
                user=user
            ).exists()

            if profile_exists:
                return redirect('dashboard')

            return redirect('profile')

        messages.error(
            request,
            'Invalid username or password. Please try again.'
        )

    return render(request, 'employees/login.html')


@login_required
def dashboard_view(request):
    profile = EmployeeProfile.objects.filter(
        user=request.user
    ).first()

    if profile is None:
        messages.warning(
            request,
            "Please complete your employee profile first."
        )
        return redirect("profile")

    feedbacks = EmployeeFeedback.objects.filter(
        employee=profile
    ).order_by("-submitted_date")

    context = {
        "profile": profile,
        "total_feedback": feedbacks.count(),
        "pending_feedback": feedbacks.filter(
            status="Submitted"
        ).count(),
        "under_review_feedback": feedbacks.filter(
            status="Under Review"
        ).count(),
        "resolved_feedback": feedbacks.filter(
            status="Resolved"
        ).count(),
        "recent_feedbacks": feedbacks[:5],
    }

    return render(
        request,
        "employees/dashboard.html",
        context
    )



@login_required
def profile_view(request):
    profile = EmployeeProfile.objects.filter(
        user=request.user
    ).first()

    if request.method == 'POST':
        form = EmployeeProfileForm(
            request.POST,
            instance=profile
        )

        if form.is_valid():
            employee_profile = form.save(commit=False)
            employee_profile.user = request.user
            employee_profile.save()

            return redirect('dashboard')
    else:
        form = EmployeeProfileForm(instance=profile)

    return render(
        request,
        'employees/profile.html',
        {'form': form}
    )



@login_required
def feedback_view(request):
    profile = EmployeeProfile.objects.filter(
        user=request.user
    ).first()

    if profile is None:
        messages.warning(
            request,
            'Please complete your employee profile first.'
        )
        return redirect('profile')

    if request.method == 'POST':
        form = EmployeeFeedbackForm(request.POST)

        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.employee = profile
            feedback.save()

            messages.success(
                request,
                'Your feedback has been submitted successfully!'
            )

            return redirect('feedback')

    else:
        form = EmployeeFeedbackForm()

    return render(
        request,
        'employees/feedback.html',
        {'form': form}
    )


@login_required
def my_feedback_view(request):
    profile = EmployeeProfile.objects.filter(user=request.user).first()

    if profile is None:
        messages.warning(request, 'Please complete your employee profile first.')
        return redirect('profile')

    feedbacks = EmployeeFeedback.objects.filter(
        employee=profile
    ).order_by('-submitted_date')

    return render(
        request,
        'employees/my_feedback.html',
        {'feedbacks': feedbacks}
    )


from django.contrib.admin.views.decorators import staff_member_required
from .models import EmployeeFeedback


@manager_required
def manager_feedback_view(request):
    feedbacks = EmployeeFeedback.objects.select_related(
        'employee',
        'employee__user'
    ).order_by('-submitted_date')

    return render(
        request,
        'employees/manager_feedback.html',
        {'feedbacks': feedbacks}
    )


@manager_required
def manager_dashboard_view(request):
    # Get all employee feedback
    feedbacks = EmployeeFeedback.objects.select_related(
        'employee',
        'employee__user'
    ).order_by('-submitted_date')

   
    manager_actions = ManagerAction.objects.select_related(
        'feedback',
        'feedback__employee',
        'feedback__employee__user'
    ).order_by('-created_date')

  
    total_feedback = feedbacks.count()
    pending_feedback = feedbacks.filter(
        status='Submitted'
    ).count()
    under_review_feedback = feedbacks.filter(
        status='Under Review'
    ).count()
    resolved_feedback = feedbacks.filter(
        status='Resolved'
    ).count()

   
    total_employees = EmployeeProfile.objects.count()
    high_severity_feedback = feedbacks.filter(
        severity='High'
    ).count()

  
    pending_actions = manager_actions.filter(
        action_status='Pending'
    ).count()
    in_progress_actions = manager_actions.filter(
        action_status='In Progress'
    ).count()
    completed_actions = manager_actions.filter(
        action_status='Completed'
    ).count()
       
    employees = EmployeeProfile.objects.select_related(
        'user'
    ).order_by('employee_id')

    employee_predictions = []

    for employee in employees:
        latest_prediction = employee.predictions.order_by(
            '-prediction_date'
        ).first()

        employee_predictions.append({
            'employee': employee,
            'prediction': latest_prediction,
        })

    context = {
        'total_employees': total_employees,
        'total_feedback': total_feedback,
        'pending_feedback': pending_feedback,
        'under_review_feedback': under_review_feedback,
        'resolved_feedback': resolved_feedback,
        'high_severity_feedback': high_severity_feedback,
        'pending_actions': pending_actions,
        'in_progress_actions': in_progress_actions,
        'completed_actions': completed_actions,
        'recent_feedbacks': feedbacks[:5],
        'recent_actions': manager_actions[:5],
        "employee_predictions": employee_predictions,
    }

    return render(
        request,
        'employees/manager_dashboard.html',
        context
    )


from django.contrib.admin.views.decorators import staff_member_required


@manager_required
def update_feedback_view(request, feedback_id):

    feedback = get_object_or_404(
        EmployeeFeedback,
        id=feedback_id
    )

    if request.method == 'POST':
        form = ManagerFeedbackForm(
            request.POST,
            instance=feedback
        )

        if form.is_valid():
            form.save()
            messages.success(
                request,
                'Feedback updated successfully!'
            )
            return redirect('manager_feedback')

    else:
        form = ManagerFeedbackForm(instance=feedback)

    return render(
        request,
        'employees/update_feedback.html',
        {
            'form': form,
            'feedback': feedback
        }
    )


@manager_required
def create_manager_action_view(request, feedback_id):

    feedback = get_object_or_404(
        EmployeeFeedback,
        id=feedback_id
    )

    if request.method == 'POST':
        form = ManagerActionForm(request.POST)

        if form.is_valid():
            action = form.save(commit=False)
            action.feedback = feedback
            action.save()

            messages.success(
                request,
                'Support action created successfully!'
            )

            return redirect('manager_feedback')

    else:
        form = ManagerActionForm()

    return render(
        request,
        'employees/create_manager_action.html',
        {
            'form': form,
            'feedback': feedback
        }
    )


@manager_required
def attrition_analytics_view(request):

    feedbacks = EmployeeFeedback.objects.all()

   
    category_labels = [
        choice[0]
        for choice in EmployeeFeedback.CATEGORY_CHOICES
    ]

    category_counts = [
        feedbacks.filter(category=category).count()
        for category in category_labels
    ]

    
    severity_labels = [
        choice[0]
        for choice in EmployeeFeedback.SEVERITY_CHOICES
    ]

    severity_counts = [
        feedbacks.filter(severity=severity).count()
        for severity in severity_labels
    ]


    status_labels = [
        choice[0]
        for choice in EmployeeFeedback.STATUS_CHOICES
    ]

    status_counts = [
        feedbacks.filter(status=status).count()
        for status in status_labels
    ]

    context = {
        'total_feedback': feedbacks.count(),
        'category_labels': category_labels,
        'category_counts': category_counts,
        'severity_labels': severity_labels,
        'severity_counts': severity_counts,
        'status_labels': status_labels,
        'status_counts': status_counts,
    }

    return render(
        request,
        'employees/analytics.html',
        context
    )



@login_required
def attrition_prediction(request):
    profile = get_object_or_404(
        EmployeeProfile,
        user=request.user
    )

  
    feedbacks = EmployeeFeedback.objects.filter(
        employee=profile
    ).order_by("-submitted_date")

    prediction = None
    error_message = None
    saved_prediction = None

    if request.method == "POST":
        try:
           
            missing_fields = []

            if profile.age is None:
                missing_fields.append("Age")

            if profile.monthly_income is None:
                missing_fields.append("Monthly Income")

            if profile.years_at_company is None:
                missing_fields.append("Years at Company")

            if profile.overtime not in ["Yes", "No"]:
                missing_fields.append("Overtime")

            if not profile.job_level:
                missing_fields.append("Job Level")

            if missing_fields:
                raise ValueError(
                    "Please complete your profile fields: "
                    + ", ".join(missing_fields)
                )

        
            job_level = str(profile.job_level).strip()

            if job_level.lower().startswith("level "):
                job_level = job_level[6:].strip()

            
            employee_data = {
                "age": int(profile.age),
                "monthly_income": float(profile.monthly_income),
                "job_level": int(job_level),
                "years_at_company": float(
                    profile.years_at_company
                ),
                "overtime": profile.overtime,
            }

          
            prediction = predict_attrition(employee_data)

            
            
            saved_prediction = AttritionPrediction.objects.create(
                employee=profile,
                model_version="LogisticRegression-5-features-v1",
                predicted_probability=prediction["probability"],
                risk_category=prediction["risk"],
                main_contributing_factors=(
                    prediction["main_contributing_factors"]
                )
            )


            messages.success(
                request,
                "Your employee-specific prediction was generated and saved."
            )

        except (ValueError, TypeError) as e:
            error_message = str(e)

        except Exception as e:
            print("Prediction error:", repr(e))
            error_message = (
                "Unable to generate the prediction. "
                "Please check your profile and trained model files."
            )

    context = {
        "profile": profile,
        "prediction": prediction,
        "saved_prediction": saved_prediction,
        "feedbacks": feedbacks[:5],
        "total_feedback": feedbacks.count(),
        "error_message": error_message,
    }

    return render(
        request,
        "employees/attrition_prediction.html",
        context
    )


@manager_required
def generate_employee_prediction_view(request, employee_id):
    if request.method != "POST":
        return redirect("manager_dashboard")

    employee = get_object_or_404(
        EmployeeProfile,
        id=employee_id
    )

    try:
        missing_fields = []

        if employee.age is None:
            missing_fields.append("Age")

        if employee.monthly_income is None:
            missing_fields.append("Monthly Income")

        if employee.years_at_company is None:
            missing_fields.append("Years at Company")

        if employee.overtime not in ["Yes", "No"]:
            missing_fields.append("Overtime")

        if not employee.job_level:
            missing_fields.append("Job Level")

        if missing_fields:
            messages.error(
                request,
                f"{employee.employee_id}: Complete profile fields: "
                + ", ".join(missing_fields)
            )
            return redirect("manager_dashboard")

        job_level = str(employee.job_level).strip()

        if job_level.lower().startswith("level "):
            job_level = job_level[6:].strip()

        employee_data = {
            "age": int(employee.age),
            "monthly_income": float(employee.monthly_income),
            "job_level": int(job_level),
            "years_at_company": float(employee.years_at_company),
            "overtime": employee.overtime,
        }

        result = predict_attrition(employee_data)

        
        AttritionPrediction.objects.create(
            employee=employee,
            model_version="LogisticRegression-5-features-v1",
            predicted_probability=result["probability"],
            risk_category=result["risk"],
            main_contributing_factors=(
                result["main_contributing_factors"]
            )
        )


        messages.success(
            request,
            f"Prediction generated for employee "
            f"{employee.employee_id}: {result['risk']} risk."
        )

    except (ValueError, TypeError) as e:
        messages.error(request, str(e))

    except Exception as e:
        print("Employee prediction error:", repr(e))
        messages.error(
            request,
            "Prediction failed. Check the employee profile and model files."
        )

    return redirect("manager_dashboard")


def logout_view(request):
    logout(request)
    messages.success(request, "You have logged out successfully.")
    return redirect("login")
