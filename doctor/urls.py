from django.urls import path
from doctor import views

urlpatterns=[
    path('doctor_register',views.doctor_register,name='doctor_register'),
    path('doctorhome',views.doctorhome,name='doctorhome'),
    path('doctor_appointments/<int:id>',views.doctor_appointments,name='doctor_appointments'),
    path('add_prescription/<int:id>',views.add_prescription,name='add_prescription'),
    path('select_hospital',views.select_hospital,name='select_hospital'),
    path('view_patients/<int:id>',views.view_patients,name='view_patients'),
    path('patient_details/<int:id>',views.patient_details,name='patient_details'),
    path('doctor/patient-prescriptions/<int:patient_id>/<int:doctor_id>/<int:hospital_id>/',views.view_patient_prescriptions,name='view_patient_prescriptions'),
    path('doctor_select_hospital_for_appointments',views.doctor_select_hospital_for_appointments,name='doctor_select_hospital_for_appointments'),
    path('edit_doctor_profile',views.edit_doctor_profile,name='edit_doctor_profile')

    
    
]