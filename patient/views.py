from django.shortcuts import render,redirect,get_object_or_404
from .models import*
from django.contrib.auth.models import User,Group
from doctor.models import *
from hospital.models import*
from datetime import datetime, timedelta
from patient.models import patient_reg_tb
from django.contrib import messages
from django.http import HttpResponse
from django.template.loader import render_to_string
from xhtml2pdf import pisa
from django.template.loader import get_template
from django.utils import timezone
from datetime import date
# Create your views here.
def userhome(request):
    specializations = doctor_reg_tb.objects.filter(
        status='approved'
    ).values_list('specialization', flat=True).distinct()

    schedules = DoctorSchedule.objects.filter(
        is_available=True,
        doctor__status='approved',
        hospital__isnull=False
    ).select_related('doctor', 'hospital')[:4]
    notifications_qs = Notification.objects.filter(
        patient__user=request.user,
        is_read=False
    ).order_by('-created_at')

    notifications = list(notifications_qs)

    notifications_qs.update(is_read=True)
    try:
        patient = patient_reg_tb.objects.get(user=request.user)
    except patient_reg_tb.DoesNotExist:
        patient = None

    appointment_count = 0
    report_count = 0
    next_appointment = None

    if patient:
        appointment_count = Appointment.objects.filter(patient=patient).count()

        next_appointment = Appointment.objects.filter(
            patient=patient,
            date__gte=timezone.now()
        ).order_by('date').first()

        report_count = PatientReport.objects.filter(patient=patient).count()

    return render(request, 'patient/user_home.html', {
        'specializations': specializations,
        'schedules': schedules,
           'appointment_count': appointment_count,
        'report_count': report_count,
        'next_appointment': next_appointment,
        'profile_status': 'Complete',
        'notifications': notifications
    })

def patient_register(request):
    if request.method == "POST":
        first_name=request.POST['first_name']
        last_name=request.POST['last_name']
        username=request.POST['username']
        email=request.POST['email']
        password=request.POST['password']
        age=request.POST['age']
        gender=request.POST['gender']
        blood_group =request.POST['blood_group']
        phone=request.POST['phone']
        address=request.POST['address']
        if User.objects.filter(username=username).exists():
           messages.error(request, "Username already exists!")
           return redirect('patient_register')
        if User.objects.filter(email=email).exists():
          messages.error(request, "Email already exists!")
          return redirect('patient_register')

        p_user=User.objects.create_user(first_name=first_name,last_name=last_name,username=username,email=email,password=password)
        p_user.save()
        patient=patient_reg_tb.objects.create(user=p_user,age=age,gender=gender,blood_group=blood_group,phone=phone,address=address)
        patient.save()
        messages.success(request,"Patient Registration successfull..")

        patient_obj,created=Group.objects.get_or_create(name='PATIENT')
        patient_obj.user_set.add(p_user)
    return render(request,'patient/patient_registration.html')


def viewdoctorsbycategory(request):
    today = date.today()

    category = request.GET.get('category', '').strip()
    doctor_name = request.GET.get('doctor_name', '').strip()
    hospital_name = request.GET.get('hospital_name', '').strip()
    location = request.GET.get('location', '').strip()

    schedules = DoctorSchedule.objects.filter(
        is_available=True,
        hospital__isnull=False,
        doctor__status='approved',
        date__gte=today      
    ).select_related('doctor', 'hospital')

    if category:
        schedules = schedules.filter(
            doctor__specialization__icontains=category
        )

    if doctor_name:
        schedules = schedules.filter(
            doctor__user__first_name__icontains=doctor_name
        )

    if hospital_name:
        schedules = schedules.filter(
            hospital__hospital_name__icontains=hospital_name
        )

    if location:
        schedules = schedules.filter(
            hospital__location__icontains=location
        )

    categories = doctor_reg_tb.objects.values_list(
        'specialization', flat=True
    ).distinct()

    return render(request, 'patient/view_doctors.html', {
        'schedules': schedules,
        'categories': categories,
        'selected_category': category,
    })
    
def book_appointment(request, doctor_id, hospital_id):
    patient = patient_reg_tb.objects.get(user=request.user)
    doctor = doctor_reg_tb.objects.get(id=doctor_id, status='approved')
    hospital = Hospital_reg_tb.objects.get(id=hospital_id)

    today = timezone.now().date()

    schedules = DoctorSchedule.objects.filter(
        doctor=doctor,
        hospital=hospital,
        is_available=True,
        date__gte=today
    ).order_by('date', 'start_time')

    if request.method == 'POST':
        schedule_id = request.POST.get('schedule_id')
        weight = request.POST.get('weight')

        schedule = get_object_or_404(
            DoctorSchedule,
            id=schedule_id,
            doctor=doctor,
            hospital=hospital,
            is_available=True,
            date__gte=today
        )

        if Appointment.objects.filter(
            doctor=doctor,
            patient=patient,
            hospital=hospital,
            date=schedule.date
        ).exists():
            messages.error(request, "You already booked an appointment on this date")
            return redirect('book_appointment', doctor_id, hospital_id)

        booked_count = Appointment.objects.filter(
            doctor=doctor,
            hospital=hospital,
            date=schedule.date
        ).count()

        if booked_count >= schedule.token_limit:
            messages.error(request, "All tokens are booked for this date")
            return redirect('book_appointment', doctor_id, hospital_id)

        token = booked_count + 1

        Appointment.objects.create(
            patient=patient,
            doctor=doctor,
            hospital=hospital,
            date=schedule.date,
            token=token,
            schedule=schedule,
            weight=weight,
            status='pending'
        )

        messages.success(request, f"Appointment booked successfully! Token: {token}")
        return redirect('my_appointments')

    return render(request, 'patient/book_appointment.html', {
        'doctor': doctor,
        'hospital': hospital,
        'schedules': schedules
    })

def my_appointments(request):
    patient = patient_reg_tb.objects.get(user=request.user)
    appointments = Appointment.objects.filter(patient=patient,status='pending').order_by('date')
    return render(request, 'patient/view_appointments.html', {'appointments': appointments})

def cancel_appointment(request, id):
    appointment = get_object_or_404(
        Appointment,
        id=id,
        patient__user=request.user,
        status='pending'
    )

    doctor = appointment.doctor
    date = appointment.date
    canceled_token = appointment.token

    appointment.delete()

    remaining_appointments = Appointment.objects.filter(
        doctor=doctor,
        date=date,
        status='pending',
        token__gt=canceled_token
    ).order_by('token')

    for appt in remaining_appointments:
        old_token = appt.token
        appt.token -= 1
        appt.save()

        Notification.objects.create(
            patient=appt.patient,
            message=(
                f"Your appointment token has changed from {old_token} "
                f"to {appt.token} for Dr. {doctor.user.first_name} on {date}."
            )
        )

    messages.success(request, "Appointment canceled successfully and tokens updated ")
    return redirect('my_appointments')


def patient_select_hospital(request):
    patient = patient_reg_tb.objects.get(user=request.user)

    hospitals = Hospital_reg_tb.objects.filter(
        prescription__patient=patient
    ).distinct()

    return render(request, 'patient/patient_select_hospital.html', {
        'hospitals': hospitals
    })

def patient_select_doctor(request,id):
    patient = patient_reg_tb.objects.get(user=request.user)
    hospital = get_object_or_404(Hospital_reg_tb, id=id)

    doctors = doctor_reg_tb.objects.filter(
        prescription__patient=patient,
        prescription__hospital=hospital
    ).distinct()

    return render(request, 'patient/select_doctor.html', {
        'hospital': hospital,
        'doctors': doctors
    })




def upload_report(request):
    patient = patient_reg_tb.objects.get(user=request.user)
    prescription_id = request.GET.get('prescription_id')
    prescription = get_object_or_404(Prescription, id=prescription_id, patient=patient)

    if request.method == "POST":
        report_name = request.POST.get('report_name')
        file = request.FILES.get('file')
        notes = request.POST.get('notes')

        if not file:
            messages.error(request, "Please select a file to upload.")
        else:
            PatientReport.objects.create(
                patient=patient,
                doctor=prescription.doctor,
                hospital=prescription.hospital,
                prescription=prescription,
                report_name=report_name,
                file=file,
                notes=notes
            )
            messages.success(request, "Report uploaded successfully!")
            return redirect('my_reports')

    return render(request, 'patient/upload_report.html', {
        'prescription': prescription
    })

def my_reports(request):
    patient = patient_reg_tb.objects.get(user=request.user)
    reports = PatientReport.objects.filter(patient=patient).order_by('-uploaded_at')
    return render(request, 'patient/my_reports.html', {'reports': reports})

def download_prescription(request, id):
    prescription = get_object_or_404(Prescription, id=id)

    if (
        request.user != prescription.patient.user and
        request.user != prescription.doctor.user
    ):
        return HttpResponse("Unauthorized", status=403)

    template = get_template('doctor/prescription_pdf.html')
    html = template.render({'prescription': prescription})

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = (
        f'attachment; filename=Prescription_{prescription.patient.user.username}.pdf'
    )

    pisa_status = pisa.CreatePDF(html, dest=response)

    if pisa_status.err:
        return HttpResponse('PDF generation error')

    return response


def patient_medical_folder(request, hospital_id, doctor_id):
    patient = patient_reg_tb.objects.get(user=request.user)

    prescriptions = Prescription.objects.filter(
        patient=patient,
        hospital_id=hospital_id,
        doctor_id=doctor_id
    ).order_by('-created_at')

    uploaded_prescription_ids = PatientReport.objects.filter(
        patient=patient
    ).values_list('prescription_id', flat=True)

    reports = PatientReport.objects.filter(
        patient=patient,
        hospital_id=hospital_id,
        doctor_id=doctor_id
    ).order_by('-uploaded_at')

    return render(request, 'patient/medical_folder.html', {
        'prescriptions': prescriptions,
        'reports': reports,
        'uploaded_prescription_ids': uploaded_prescription_ids
    })


def edit_patient_profile(request):
    patient = patient_reg_tb.objects.get(user=request.user)

    if request.method == 'POST':
        patient.age = request.POST.get('age')
        patient.gender = request.POST.get('gender')
        patient.blood_group = request.POST.get('blood_group')
        patient.phone = request.POST.get('phone')
        patient.address = request.POST.get('address')

        patient.save()
        messages.success(request, "Profile updated successfully")
        return redirect('userhome')

    return render(request, 'patient/edit_profile.html', {
        'patient': patient
    })