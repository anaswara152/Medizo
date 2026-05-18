from django.db import models
from django.contrib.auth.models import User
# Create your models here.

class Hospital_reg_tb(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    hospital_name = models.CharField(max_length=200)
    address = models.TextField()
    location = models.CharField(max_length=150)
    facilities = models.TextField()
    registration_certificate=models.FileField(upload_to='proof',default='null')  
    status = models.CharField(max_length=100,default='pending')



class DoctorSchedule(models.Model):
    doctor = models.ForeignKey('doctor.doctor_reg_tb', on_delete=models.CASCADE)
    hospital=models.ForeignKey(Hospital_reg_tb,on_delete=models.CASCADE,null=True,blank=True)
    date= models.DateField(null=True,blank=True)
    start_time = models.TimeField()
    end_time = models.TimeField()
    token_limit = models.IntegerField(default=5)
    is_available = models.BooleanField(default=True)
