from django.db import models
from django.contrib.auth.models import User
from hospital.models import Hospital_reg_tb,DoctorSchedule

# Create your models here.


class patient_reg_tb(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    age = models.IntegerField()
    gender = models.CharField(max_length=20)
    blood_group = models.CharField(max_length=10, null=True, blank=True)
    phone=models.CharField(max_length=10)
    address = models.TextField()



class Appointment(models.Model):
    patient = models.ForeignKey(patient_reg_tb, on_delete=models.CASCADE)
    doctor = models.ForeignKey('doctor.doctor_reg_tb', on_delete=models.CASCADE)
    hospital = models.ForeignKey(Hospital_reg_tb, on_delete=models.CASCADE)
    date = models.CharField(max_length=100)
    token = models.IntegerField(default=0)
    schedule = models.ForeignKey(DoctorSchedule, on_delete=models.CASCADE,null=True,blank=True)  
    weight = models.DecimalField(max_digits=5, decimal_places=2,null=True,blank=True)   
    status = models.CharField(max_length=20,default='pending')


class PatientReport(models.Model):
    patient = models.ForeignKey('patient.patient_reg_tb', on_delete=models.CASCADE)
    doctor = models.ForeignKey('doctor.doctor_reg_tb', on_delete=models.SET_NULL, null=True, blank=True)
    hospital = models.ForeignKey('hospital.Hospital_reg_tb', on_delete=models.SET_NULL, null=True, blank=True)
    prescription = models.ForeignKey('doctor.Prescription', on_delete=models.SET_NULL, null=True, blank=True)
    report_name = models.CharField(max_length=200)
    file = models.FileField(upload_to='patient_reports/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True, null=True) 
    
    
class Notification(models.Model):
    patient = models.ForeignKey(patient_reg_tb, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)