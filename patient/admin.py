from django.contrib import admin
from .models import *


# Register your models here.

admin.site.register(Appointment)
admin.site.register(patient_reg_tb)
admin.site.register(PatientReport)
admin.site.register(Notification)