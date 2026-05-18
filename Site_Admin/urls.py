from django.urls import path
from Site_Admin import views

urlpatterns=[
    path('adminhome',views.adminhome,name='adminhome'),
    path('pendinghospitals',views.pendinghospitals,name='pendinghospitals'),
    path('acccept_hospital/<int:id>',views.acccept_hospital,name='acccept_hospital'),
    path('reject_hospital/<int:id>',views.reject_hospital,name='reject_hospital'),
    path('view_removed_hp',views.view_removed_hp,name='view_removed_hp'),
    path('approved_hospitals',views.approved_hospitals,name='approved_hospitals')

]