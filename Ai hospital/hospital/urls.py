from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('admin-register/', views.admin_register, name='admin_register'),
    path('doctor-register/', views.doctor_register, name='doctor_register'),
    path('patient-register/', views.patient_register, name='patient_register'),
    path('doctor-list/', views.doctor_list, name='doctor_list'),
    path('doctor/<int:doctor_id>/toggle-availability/', views.doctor_toggle_availability, name='doctor_toggle_availability'),
    path('patient-list/', views.patient_list, name='patient_list'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-report/', views.admin_report, name='admin_report'),
    path('ai-checker/', views.ai_checker, name='ai_checker'),
]