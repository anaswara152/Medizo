from django.db import models
from django.contrib.auth.models import User
from hospital.models import Hospital_reg_tb
from patient.models import Appointment,patient_reg_tb
from hospital.models import Hospital_reg_tb

# Create your models here.
class doctor_reg_tb(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    specialization = models.CharField(max_length=100)
    qualification = models.CharField(max_length=200)
    experience_years = models.IntegerField()
    profile_photo=models.FileField(upload_to='profile',null=True,blank=True)
    registration_no = models.CharField(max_length=100) 
    hospitalid=models.ManyToManyField(Hospital_reg_tb)
    status=models.CharField(max_length=100,default='pending')



class Prescription(models.Model):
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE)
    patient = models.ForeignKey(patient_reg_tb, on_delete=models.CASCADE)
    doctor = models.ForeignKey('doctor.doctor_reg_tb', on_delete=models.CASCADE)
    hospital = models.ForeignKey(Hospital_reg_tb, on_delete=models.CASCADE)
    medicines = models.TextField()
    lab_tests = models.TextField(default='null')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
