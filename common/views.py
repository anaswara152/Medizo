from django.shortcuts import render,redirect
from patient.models import*
from doctor.models import*
from hospital.models import*
from django.contrib.auth import authenticate,login,get_user_model
from django.contrib import messages
from django.utils.crypto import get_random_string
from django.contrib.auth.hashers import make_password
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.template.loader import render_to_string
from django.core.mail import send_mail
from django.conf import settings
from django.urls import reverse

# Create your views here.
def home(request):
    doctor_name = request.GET.get('doctor_name', '').strip()
    specialization = request.GET.get('specialization', '').strip()
    hospital_id = request.GET.get('hospital_id', '').strip()

    doctors = doctor_reg_tb.objects.none()
    is_search = False

    if request.GET:
        is_search = True
        doctors = doctor_reg_tb.objects.filter(status='approved')

        if doctor_name:
            doctors = doctors.filter(
                user__first_name__icontains=doctor_name
            )

        if specialization:
            doctors = doctors.filter(
                specialization=specialization
            )

        if hospital_id:
            doctors = doctors.filter(
                hospitalid__id=hospital_id
            )

    hospitals = Hospital_reg_tb.objects.filter(status='approved')

    specializations = (
        doctor_reg_tb.objects
        .filter(status='approved')
        .values_list('specialization', flat=True)
        .distinct()
        .order_by('specialization')
    )

    return render(request, 'common/home.html', {
        'doctors': doctors,
        'hospitals': hospitals,
        'specializations': specializations,
        'is_search': is_search
    })




def login_users(request):
    if request.user.is_authenticated:
        if request.user.groups.filter(name="PATIENT").exists():
            return redirect('userhome')
        elif request.user.groups.filter(name="DOCTOR").exists():
            return redirect('doctorhome')
        elif request.user.groups.filter(name="HOSPITAL").exists():
            return redirect('hospitalhome')
        else:
            return redirect('adminhome')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            
            if user.groups.filter(name="HOSPITAL").exists():
                hospital= Hospital_reg_tb.objects.get(user=user)
                if hospital.status == "pending":
                    messages.error(request, "Your account is not approved yet!")
                    return redirect('login_users')
                if hospital.status == "removed":
                    messages.error(request, "Your account is removed!")
                    return redirect('login_users')
                login(request, user)
                return redirect('hospitalhome')

            elif user.groups.filter(name="DOCTOR").exists():
                doctor =doctor_reg_tb.objects.get(user=user)
                if doctor.status == "pending":
                    messages.error(request, "Your account is not approved yet!")
                    return redirect('login_users')
                if doctor.status == "removed":
                    messages.error(request, "Your account is removed!")
                    return redirect('login_users')
                login(request, user)
                return redirect('doctorhome')

            elif user.groups.filter(name="PATIENT").exists():
                login(request, user)
                return redirect('userhome')

            else:  
                login(request, user)
                return redirect('adminhome')
        else:
            messages.error(request, "User credentials are not correct")
            return redirect('login_users')
    return render(request,'common/login.html')




def logoutuser(request):
     if request.user.is_authenticated:
           request.session.flush()
     return redirect('home')


def forgot_password_for_all(request):
    if request.method == 'POST':
        username = request.POST['username']
        new_password = request.POST['new_password']
        confirm_password = request.POST['confirm_password']

        if new_password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect('forgot_password')

        try:
            user = User.objects.get(username=username)
            user.set_password(new_password)
            user.save()
            messages.success(request, "Password reset successful. Please login.")
            return redirect('login_users')
        except User.DoesNotExist:
            messages.error(request, "User not found")
            return redirect('forgot_password')

    return render(request, 'common/forgot_password.html')