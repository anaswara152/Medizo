from django.shortcuts import render,get_object_or_404,redirect
from .models import*
from django.contrib.auth.models import User,Group
from doctor.models import doctor_reg_tb
from django.contrib import messages
# Create your views here.
def hospitalhome(request):
    return render(request,'hospital/hospital_home.html')

def hospital_register(request):
    if request.method == 'POST':
        username=request.POST['username']
        password=request.POST['password']
        email=request.POST['email']
        hospital_name=request.POST['hospital_name']
        address=request.POST['address']
        location=request.POST['location']
        facilities=request.POST['facilities']
        registration_certificate=request.FILES['registration_certificate']
        if User.objects.filter(username=username).exists():
           messages.error(request, "Username already exists!")
           return redirect('hospital_register')
        if User.objects.filter(email=email).exists():
            messages.error(request,'Email already exists!')
            return redirect('hospital_register')
        huser=User.objects.create_user(username=username,password=password,email=email)
        huser.save()
        hospital=Hospital_reg_tb.objects.create(user=huser,hospital_name=hospital_name,address=address,location=location,facilities=facilities,registration_certificate=registration_certificate)
        hospital.save()
        messages.success(request,"Hospital Registration successfull..")
        hospital_obj,created=Group.objects.get_or_create(name='HOSPITAL')
        hospital_obj.user_set.add(huser)
    return render(request,'hospital/hospital_registration.html')

def view_doctors(request):
   hospitals=get_object_or_404(Hospital_reg_tb,user=request.user)
   doctors=doctor_reg_tb.objects.filter(hospitalid=hospitals,status='pending')
   return render(request,'hospital/view_doctors.html',{'d':doctors})

def view_accepted_doctors(request):
   hospitals=get_object_or_404(Hospital_reg_tb,user=request.user)
   doctors=doctor_reg_tb.objects.filter(hospitalid=hospitals,status='approved')
   return render(request,'hospital/accepted_doctors.html',{'acceptedoctors':doctors})

def acccept_doctors(request,id):
     doctor_reg_tb.objects.filter(id=id).update(status='approved')
     
     return redirect('hospitalhome')

def reject_doctors(request,id):
    doctor_reg_tb.objects.filter(id=id).update(status='removed')
    return redirect('hospitalhome')

def view_removed_doctors(request):
   hospital=get_object_or_404(Hospital_reg_tb,user=request.user)
   doctors=doctor_reg_tb.objects.filter(hospitalid=hospital,status='removed')
   return render(request,'hospital/removed_doctors.html',{'removedoctors':doctors})

def add_schedule(request, id):
    hospital = get_object_or_404(Hospital_reg_tb, user=request.user)

    doctor = get_object_or_404(doctor_reg_tb, id=id,hospitalid=hospital)
    
    if request.method == "POST":
        date = request.POST['date']
        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time')
        is_available = True if request.POST.get('is_available') == 'on' else False

        DoctorSchedule.objects.create(
            doctor=doctor,
            date=date,
            start_time=start_time,
            end_time=end_time,
            is_available=is_available,
            hospital=hospital
        )
        return redirect('view_schedules')

    return render(request, 'hospital/add_schedule.html', {'doctor': doctor})

def view_schedules(request):
    hospital = Hospital_reg_tb.objects.get(user=request.user)

    scheduledata = DoctorSchedule.objects.filter(
       hospital=hospital
    )

    return render(
        request,
        'hospital/view_schedules.html',
        {'schedules': scheduledata}
    )
def edit_schedule(request, id):
    schedule = get_object_or_404(DoctorSchedule, id=id)
    hospital = Hospital_reg_tb.objects.get(user=request.user)

    if not schedule.doctor.hospitalid.filter(id=hospital.id).exists():
        return redirect('hospitalhome')

    if request.method == "POST":
        schedule.date = request.POST.get('date')
        schedule.start_time = request.POST.get('start_time')
        schedule.end_time = request.POST.get('end_time')
        schedule.token_limit = request.POST.get('token_limit')
        schedule.is_available = True if request.POST.get('is_available') == 'on' else False
        schedule.save()

        return redirect('view_schedules')

    return render(request, 'hospital/edit_schedule.html', {
        'schedule': schedule
    })



def add_doctors(request):
    hospital = Hospital_reg_tb.objects.get(user=request.user)

    if request.method == "POST":
        first_name = request.POST['first_name']
        last_name = request.POST['last_name']
        username = request.POST['username']
        password = request.POST['password']
        specialization = request.POST['specialization']
        qualification = request.POST['qualification']
        experience_years = request.POST['experience_years']
        registration_no = request.POST['registration_no']
        profile_photo = request.FILES.get('profile_photo') 

        d_user = User.objects.create_user(
            first_name=first_name,
            last_name=last_name,
            username=username,
            password=password
        )

        doctor = doctor_reg_tb.objects.create(
            user=d_user,
            specialization=specialization,
            qualification=qualification,
            experience_years=experience_years,
            registration_no=registration_no,
            status='approved',
            profile_photo=profile_photo
        )

        doctor.hospitalid.add(hospital)

        doctor_group, created = Group.objects.get_or_create(name='DOCTOR')
        doctor_group.user_set.add(d_user)

        messages.success(request, 'Doctor added successfully')

    return render(request, 'hospital/add_doctors.html')

