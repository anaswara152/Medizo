from django.urls import path
from patient import views

urlpatterns=[
    path('patient_register',views.patient_register,name='patient_register'),
    path('userhome',views.userhome,name='userhome'),
    path('viewdoctorsbycategory',views.viewdoctorsbycategory,name='viewdoctorsbycategory'),
    path('book_appointment/<int:doctor_id>/<int:hospital_id>',views.book_appointment,name='book_appointment'),
    path('my_appointments',views.my_appointments,name='my_appointments'),
    path('patient_select_hospital',views.patient_select_hospital,name='patient_select_hospital'),
    path('patient_select_doctor/<int:id>',views.patient_select_doctor,name='patient_select_doctor'),
    path('upload_report',views.upload_report,name='upload_report'),
    path('my_reports',views.my_reports,name='my_reports'),
    path('download_prescription/<int:id>',views.download_prescription,name='download_prescription'),
    path('patient/medical-folder/<int:hospital_id>/<int:doctor_id>/',views.patient_medical_folder,name='patient_medical_folder'),
    path('edit_patient_profile',views.edit_patient_profile,name='edit_patient_profile'),
    path('cancel_appointment/<int:id>',views.cancel_appointment,name='cancel_appointment')
    
]