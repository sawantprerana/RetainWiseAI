from django.urls import path
from . import views

urlpatterns = [
    path('', views.register_view, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('profile/', views.profile_view, name='profile'),
    path('feedback/', views.feedback_view, name='feedback'),
    path('my-feedback/', views.my_feedback_view, name='my_feedback'),
    path('manager/feedback/', views.manager_feedback_view,name='manager_feedback'),
    
    path('manager/feedback/<int:feedback_id>/update/',views.update_feedback_view,name='update_feedback'),
    path('manager/feedback/<int:feedback_id>/action/',views.create_manager_action_view,name='create_manager_action'),
    path('manager/analytics/',views.attrition_analytics_view,name='attrition_analytics'),
    path("attrition-prediction/",views.attrition_prediction,name="attrition_prediction"),
    path("logout/", views.logout_view, name="logout"),
    path('manager/dashboard/',views.manager_dashboard_view,name='manager_dashboard'),
    path( "manager/predict-employee/<int:employee_id>/",views.generate_employee_prediction_view,name="generate_employee_prediction",),


]
