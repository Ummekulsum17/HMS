from django.db import models
from django.contrib.auth.models import User

class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    specialization = models.CharField(max_length=100)
    is_available = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Dr. {self.user.username}"

class Patient(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    age = models.IntegerField()
    blood_group = models.CharField(max_length=10)
    
    def __str__(self):
        return self.user.username

class MedicalData(models.Model):
    disease = models.CharField(max_length=100)
    symptoms = models.TextField()
    cure = models.TextField()

    def __str__(self):
        return self.disease