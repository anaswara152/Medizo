from django.shortcuts import render,redirect,get_object_or_404
from .models import*
from django.contrib.auth.models import User,Group
from patient.models import*
from django.contrib import messages
# Create your views here.

def doctorhome(request):
    return render(request,'doctor/doctor_home.html')

def doctor_register(request):
    if request.method=='POST':
        first_name=request.POST['first_name']
        last_name=request.POST['last_name']
        username=request.POST['username']
        password=request.POST['password']
        specialization=request.POST['specialization']
        qualification=request.POST['qualification']
        experience_years=request.POST['experience_years']
        registration_no=request.POST['registration_no']
        hospitalid = request.POST.getlist('hospitals')
        profile_photo = request.FILES.get('profile_photo')
        if User.objects.filter(username=username).exists():
           messages.error(request, "Username already exists!")
           return redirect('doctor_register')
        d_user=User.objects.create_user(first_name=first_name,last_name=last_name,username=username,password=password)
        d_user.save()

        doctor=doctor_reg_tb.objects.create(user=d_user,specialization=specialization,qualification=qualification,experience_years=experience_years,registration_no=registration_no,profile_photo=profile_photo)
        if hospitalid:
            doctor.hospitalid.set(hospitalid)
        doctor.save()
        messages.success(request,"Doctor Registration successfull..")
        doctor_obj,created=Group.objects.get_or_create(name='DOCTOR')
        doctor_obj.user_set.add(d_user)
    get_hospital=Hospital_reg_tb.objects.all() 
    return render(request,'doctor/doctor_registration.html',{'h':get_hospital})

def doctor_select_hospital_for_appointments(request):
    doctor = doctor_reg_tb.objects.get(user=request.user)

    hospitals = doctor.hospitalid.all()

    return render(request, 'doctor/select_hospital_appointments.html', {
        'hospitals': hospitals
    })


def doctor_appointments(request,id):
    doctor = doctor_reg_tb.objects.get(user=request.user)
    hospital = get_object_or_404(Hospital_reg_tb, id=id)

    if not doctor.hospitalid.filter(id=hospital.id).exists():
        return redirect('doctorhome')

    appointments = Appointment.objects.filter(
        doctor=doctor,
        hospital=hospital,
        status='pending'
    ).order_by('date', 'token')

    return render(request, 'doctor/appointments.html', {
        'appointments': appointments,
        'hospital': hospital
    })


def add_prescription(request, id):
    appointment = get_object_or_404(Appointment, id=id)
    doctor = doctor_reg_tb.objects.get(user=request.user)

    if appointment.doctor != doctor:
        return redirect('doctor_appointments')

    previous_prescriptions = Prescription.objects.filter(
        patient=appointment.patient,
        hospital=appointment.hospital
    ).exclude(appointment=appointment).order_by('-created_at')

    if request.method == "POST":
        medicines = request.POST.get('medicines')
        lab_tests = request.POST.get('lab_tests')
        notes = request.POST.get('notes')

        Prescription.objects.create(
            appointment=appointment,
            patient=appointment.patient,
            doctor=doctor,
            hospital=appointment.hospital,
            medicines=medicines,
            lab_tests=lab_tests,
            notes=notes
        )

        appointment.status = 'completed'
        appointment.save()
        messages.success(request, "Prescription saved successfully")

        return redirect('doctor_appointments', appointment.hospital.id)

    return render(request, 'doctor/add_prescription.html', {
        'appointment': appointment,
        'previous_prescriptions': previous_prescriptions
    })



def select_hospital(request):
    doctor = doctor_reg_tb.objects.get(user=request.user)

    hospitals = doctor.hospitalid.all()   

    return render(request, 'doctor/select_hospital.html', {
        'hospitals': hospitals
    })
def view_patients(request, id):
    doctor = doctor_reg_tb.objects.get(user=request.user)
    hospital = get_object_or_404(Hospital_reg_tb, id=id)

    if not doctor.hospitalid.filter(id=hospital.id).exists():
        return redirect('doctorhome')

    appointments = Appointment.objects.filter(
        hospital=hospital
    ).select_related('patient__user', 'doctor__user')

    for a in appointments:
        a.previous_consultations = Appointment.objects.filter(
            patient=a.patient,
            hospital=hospital
        ).exclude(doctor=doctor)

    return render(request, 'doctor/view_patients.html', {
        'hospital': hospital,
        'appointments': appointments,
        'current_doctor': doctor
    })


def patient_details(request, id):
    doctor = doctor_reg_tb.objects.get(user=request.user)
    patient = get_object_or_404(patient_reg_tb, id=id)

    if not Appointment.objects.filter(
        doctor=doctor,
        patient=patient
    ).exists():
        return redirect('doctorhome')

    appointments = Appointment.objects.filter(
        doctor=doctor,
        patient=patient
    ).order_by('-date')

    prescriptions = Prescription.objects.filter(
        doctor=doctor,
        patient=patient
    ).order_by('-created_at')

    reports = PatientReport.objects.filter(
        doctor=doctor,
        patient=patient
    ).order_by('-uploaded_at')

    return render(request, 'doctor/patient_details.html', {
        'patient': patient,
        'appointments': appointments,
        'prescriptions': prescriptions,
        'reports': reports
    })


def view_patient_prescriptions(request, patient_id, doctor_id, hospital_id):
    doctor = doctor_reg_tb.objects.get(user=request.user)

    patient = get_object_or_404(patient_reg_tb, id=patient_id)
    hospital = get_object_or_404(Hospital_reg_tb, id=hospital_id)

    if not doctor.hospitalid.filter(id=hospital.id).exists():
        return redirect('doctorhome')

    prescriptions = Prescription.objects.filter(
        patient=patient,
        doctor_id=doctor_id,
        hospital=hospital
    ).order_by('-created_at')

    return render(request, 'doctor/view_other_prescriptions.html', {
        'patient': patient,
        'prescriptions': prescriptions
    })

def edit_doctor_profile(request):
    doctor =doctor_reg_tb.objects.get(user=request.user)
    

    if request.method == 'POST':
        doctor.specialization = request.POST.get('specialization',doctor.specialization)
        doctor.qualification = request.POST.get('qualification',doctor.qualification)
        doctor.experience_years = request.POST.get('experience_years')
        doctor.save()
        messages.success(request, "Profile updated successfully ")
        return redirect('doctorhome')

    return render(request, 'doctor/edit_profile.html', {
        'doctor':doctor
    })


