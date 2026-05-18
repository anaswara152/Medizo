from django.shortcuts import render,redirect
from hospital.models import Hospital_reg_tb

# Create your views here.

def adminhome(request):
    total = Hospital_reg_tb.objects.count()
    approved = Hospital_reg_tb.objects.filter(status='approved').count()
    pending = Hospital_reg_tb.objects.filter(status='pending').count()
    removed = Hospital_reg_tb.objects.filter(status='removed').count()

    recent = Hospital_reg_tb.objects.order_by('-id')[:5]

    return render(request,'admin/admin_home.html',{
        'total': total,
        'approved': approved,
        'pending': pending,
        'removed': removed,
        'recent': recent
    })


def pendinghospitals(request):
    hospitals=Hospital_reg_tb.objects.filter(status='pending')
    return render(request,'admin/view_hospitals.html',{'h':hospitals})


def acccept_hospital(request,id):
     Hospital_reg_tb.objects.filter(id=id).update(status='approved')
     
     return redirect('adminhome')

def reject_hospital(request,id):
    Hospital_reg_tb.objects.filter(id=id).update(status='removed')
    return redirect('adminhome')

def view_removed_hp(request):
    rh=Hospital_reg_tb.objects.filter(status='removed')
    return render(request,'admin/removed_hospitals.html',{'removedhospitals':rh})


def approved_hospitals(request):
    ah=Hospital_reg_tb.objects.filter(status='approved')
    return render(request,'admin/approved_hospital.html',{'approvedhospitals':ah})