from django.contrib import admin
from .models import Doctor, Patient, MedicalData

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('user', 'specialization', 'is_available')
    list_editable = ('is_available',)
    search_fields = ('user__username', 'specialization')

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('user', 'age', 'blood_group')
    search_fields = ('user__username', 'blood_group')

@admin.register(MedicalData)
class MedicalDataAdmin(admin.ModelAdmin):
    list_display = ('disease',)
    search_fields = ('disease', 'symptoms')
