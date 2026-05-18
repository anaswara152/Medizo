from django.urls import path
from hospital import views

urlpatterns=[
    path('hospital_register',views.hospital_register,name='hospital_register'),
    path('hospitalhome',views.hospitalhome,name='hospitalhome'),
    path('view_doctors',views.view_doctors,name='view_doctors'),
    path('acccept_doctors/<int:id>',views.acccept_doctors,name='acccept_doctors'),
    path('reject_doctors/<int:id>',views.reject_doctors,name='reject_doctors'),
    path('add_schedule/<int:id>',views.add_schedule,name='add_schedule'),
    path('view_schedules',views.view_schedules,name='view_schedules'),
    path('edit_schedule/<int:id>',views.edit_schedule,name='edit_schedule'),
    path('add_doctors',views.add_doctors,name='add_doctors'),
    path('view_accepted_doctors',views.view_accepted_doctors,name='view_accepted_doctors'),
    path('view_removed_doctors',views.view_removed_doctors,name='view_removed_doctors')
    
]