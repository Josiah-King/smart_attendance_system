from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.http import HttpResponseForbidden
from django.http import JsonResponse
from django.http import HttpResponse
from .models import Student, Attendance, AttendanceSession
from .forms import StudentForm, CourseForm, LecturerForm, ProgrammeForm
from datetime import date
import face_recognition
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
import numpy as np
import base64
import cv2
import json
import os
from django.core.files.base import ContentFile
from django.utils import timezone
import io
from django.conf import settings
from PIL import Image
from .models import Course, Lecturer, Programme
from django.template.loader import get_template
from xhtml2pdf import pisa

now = timezone.now()

@login_required
def redirect_user(request):
    if request.user.groups.filter(name='Admin').exists():
        return redirect('admin_dashboard')
    else:
        return redirect('lecturer_dashboard')


@login_required
@staff_member_required
def admin_dashboard(request):
    if not request.user.groups.filter(name='Admin').exists():
        return HttpResponseForbidden("You are not authorized to access this page.")
    return render(request, 'attendance/admin_dashboard.html')


@login_required
def lecturer_dashboard(request):
    try:
        lecturer = request.user.lecturer
    except:
        return redirect('admin_dashboard')
    courses = Course.objects.filter(lecturer=lecturer)
    return render(request, 'attendance/lecturer_dashboard.html', {
        'courses': courses
    })


def course_report(request, course_id):

    course = get_object_or_404(Course, id=course_id)

    sessions = AttendanceSession.objects.filter(course=course).order_by('-date')

    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    if start_date and end_date:
        sessions = sessions.filter(date__range=[start_date, end_date])

    context = {
        'course': course,
        'sessions': sessions,
        'start_date': start_date,
        'end_date': end_date
    }

    return render(request, 'attendance/course_report.html', context)


def student_attendance_report(request, course_id):

    course = get_object_or_404(Course, id=course_id)

    total_sessions = AttendanceSession.objects.filter(course=course).count()

    students = Student.objects.filter(programme=course.programme)

    student_summary = []

    for student in students:

        attended = Attendance.objects.filter(
            student=student,
            session__course=course,
            status='Present'
        ).count()

        if total_sessions > 0:
            percentage = (attended / total_sessions) * 100
        else:
            percentage = 0

        student_summary.append({
            'student': student,
            'attended': attended,
            'total': total_sessions,
            'percentage': round(percentage, 2)
        })

    context = {
        'course': course,
        'student_summary': student_summary,
        'total_sessions': total_sessions
    }

    return render(request, 'attendance/student_attendance_report.html', context)

def session_report(request, session_id):

    session = get_object_or_404(AttendanceSession, id=session_id)

    course = session.course

    students = Student.objects.filter(programme=course.programme)

    attendance_records = Attendance.objects.filter(session=session)

    present_students = [record.student.id for record in attendance_records]

    report_data = []

    for student in students:

        attendance = attendance_records.filter(student=student).first()

        if attendance:
            status = attendance.status
            time_marked = attendance.time_marked
        else:
            status = "Absent"
            time_marked = None

        report_data.append({
            'student': student,
            'status': status,
            'time': time_marked
        })

    total_students = students.count()
    present_count = attendance_records.count()
    absent_count = total_students - present_count

    return render(request, 'attendance/session_report.html', {
        'session': session,
        'report_data': report_data,
        'total_students': total_students,
        'present_count': present_count,
        'absent_count': absent_count
    })


def render_to_pdf(template_src, context_dict):
    template = get_template(template_src)
    html = template.render(context_dict)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="report.pdf"'

    pisa_status = pisa.CreatePDF(html, dest=response)

    if pisa_status.err:
        return HttpResponse('Error generating PDF')

    return response


def session_report_pdf(request, session_id):

    session = get_object_or_404(AttendanceSession, id=session_id)

    course = session.course

    # Get all students in the programme
    students = Student.objects.filter(programme=course.programme)

    records = []

    for student in students:

        attendance = Attendance.objects.filter(
            session=session,
            student=student
        ).first()

        if attendance:
            status = attendance.status
            time_marked = attendance.time_marked
        else:
            status = "Absent"
            time_marked = "-"

        records.append({
            "student": student,
            "status": status,
            "time": time_marked
        })

    context = {
        "session": session,
        "records": records
    }

    return render_to_pdf('attendance/session_report_pdf.html', context)


def student_summary_pdf(request, course_id):

    course = get_object_or_404(Course, id=course_id)

    total_sessions = AttendanceSession.objects.filter(course=course).count()

    students = Student.objects.filter(programme=course.programme)

    student_summary = []

    for student in students:

        attended = Attendance.objects.filter(
            student=student,
            session__course=course,
            status='Present'
        ).count()

        if total_sessions > 0:
            percentage = (attended / total_sessions) * 100
        else:
            percentage = 0

        student_summary.append({
            'student': student,
            'attended': attended,
            'total': total_sessions,
            'percentage': round(percentage, 2)
        })

    context = {
        'course': course,
        'student_summary': student_summary,
        'total_sessions': total_sessions
    }

    return render_to_pdf('attendance/student_summary_pdf.html', context)

# Home Page
def home(request):
    return render(request, 'attendance/home.html')


# List All Students
@login_required
@staff_member_required
def students_list(request):
    students = Student.objects.all()
    return render(request, 'attendance/students.html', {'students': students})


# Attendance Records
def attendance_records(request):
    records = Attendance.objects.all().order_by('-date', '-time')
    return render(request, 'attendance/records.html', {'records': records})


# Add Student
@login_required
@staff_member_required
def add_student(request):
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES)
        captured_image = request.POST.get('captured_image')  # base64 image

        if form.is_valid():
            # 1️⃣ Create student object but DON'T save yet
            student = form.save(commit=False)

            # 2️⃣ Handle image (camera OR file upload)
            image_file = None

            if captured_image:
                # ---- from live camera (base64) ----
                try:
                    format, imgstr = captured_image.split(';base64,')
                    ext = format.split('/')[-1]

                    image_file = ContentFile(
                        base64.b64decode(imgstr),
                        name=f"{student.student_id}.{ext}"
                    )
                except Exception:
                    form.add_error(None, "Invalid captured image")
                    return render(request, 'attendance/add_student.html', {'form': form})

            elif 'photo' in request.FILES:
                # ---- from file upload ----
                image_file = request.FILES['photo']

            # If no image provided → reject
            if not image_file:
                form.add_error(None, "Student photo is required")
                return render(request, 'attendance/add_student.html', {'form': form})

            # Attach image to model (still NOT saved to disk yet)
            student.photo = image_file

            # TEMPORARY SAVE (this creates the file on disk)
            student.save()

            # Now it's SAFE to access student.photo.path
            image_path = student.photo.path

            # Load image and compute face encoding
            image = face_recognition.load_image_file(image_path)
            encodings = face_recognition.face_encodings(image)

            if not encodings:
                # No face detected → rollback
                student.delete()
                form.add_error(None, "No face detected in the image")
                return render(request, 'attendance/add_student.html', {'form': form})

            # Store face encoding
            student.face_encoding = json.dumps(encodings[0].tolist())
            student.save(update_fields=['face_encoding'])

            return redirect('students_programmes')

        else:
            print(form.errors)

    else:
        form = StudentForm()

    return render(request, 'attendance/add_student.html', {'form': form})

@login_required
@staff_member_required
def students_programmes(request):
    programmes = Programme.objects.all()

    return render(request, 'attendance/students_programmes.html', {
        'programmes': programmes
    })

@login_required
@staff_member_required
def programme_students(request, programme_id):

    programme = Programme.objects.get(id=programme_id)

    students = Student.objects.filter(programme=programme)

    return render(request, 'attendance/programme_students.html', {
        'programme': programme,
        'students': students
    })

@login_required
def start_attendance(request, course_id):

    course = Course.objects.get(id=course_id)

    session = AttendanceSession.objects.create(
        course=course,
        lecturer=request.user
    )

    request.session['course_id'] = course.id
    request.session['attendance_session_id'] = session.id

    return render(request, 'attendance/start_attendance.html', {
        'course': course
    })

@login_required
def attendance_records(request):

    sessions = AttendanceSession.objects.filter(
        lecturer=request.user
    ).order_by('-date')

    return render(request, 'attendance/attendance_sessions.html', {
        'sessions': sessions
    })

def recognize_face(request):

    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid request'})

    image_data = request.POST.get('image')

    if not image_data:
        return JsonResponse({'status': 'no_image'})

    header, encoded = image_data.split(',', 1)

    frame = cv2.imdecode(
        np.frombuffer(base64.b64decode(encoded), np.uint8),
        cv2.IMREAD_COLOR
    )

    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    course_id = request.session.get('course_id')

    if not course_id:
        return JsonResponse({'status': 'no_course'})

    try:
        course = Course.objects.get(id=course_id)
    except Course.DoesNotExist:
        return JsonResponse({'status': 'invalid_course'})

    # -----------------------------
    # Load students from same programme
    # -----------------------------
    students = Student.objects.filter(
        programme=course.programme
    ).exclude(face_encoding__isnull=True)

    known_encodings = []
    known_names = []

    for student in students:
        encoding = np.fromstring(student.face_encoding.strip('[]'), sep=',')
        known_encodings.append(encoding)
        known_names.append(student.name)

    face_locations = face_recognition.face_locations(rgb_frame)
    face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

    if not face_encodings:
        return JsonResponse({'status': 'no_face'})


    for face_encoding in face_encodings:

        distances = face_recognition.face_distance(known_encodings, face_encoding)
        best_match_index = np.argmin(distances)

        if distances[best_match_index] < 0.5:

            name = known_names[best_match_index]

            try:
                student = Student.objects.get(name=name)
            except Student.DoesNotExist:
                return JsonResponse({'status': 'unknown'})

            session_id = request.session.get('attendance_session_id')

            if not session_id:
                return JsonResponse({'status': 'no_session'})

            try:
                session = AttendanceSession.objects.get(id=session_id)
            except AttendanceSession.DoesNotExist:
                return JsonResponse({'status': 'invalid_session'})

            attendance, created = Attendance.objects.get_or_create(
                session=session,
                student=student,
                defaults={'status': 'Present'}
            )

            return JsonResponse({
                'status': 'recognized',
                'name': student.name,
                'photo': student.photo.url if student.photo else '',
                'already_marked': not created
            })

    return JsonResponse({'status': 'unknown'})

@login_required
def add_programme(request):
    if request.method == "POST":
        form = ProgrammeForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('view_programmes')
    else:
        form = ProgrammeForm()

    return render(request, 'attendance/add_programme.html', {'form': form})


@login_required
def programmes(request):
    programmes = Programme.objects.all()
    return render(request, 'attendance/programmes.html', {
        'programmes': programmes
    })


@login_required
def programme_courses(request, programme_id):
    programme = Programme.objects.get(id=programme_id)
    courses = Course.objects.filter(programme=programme)

    return render(request, 'attendance/programme_courses.html', {
        'programme': programme,
        'courses': courses
    })

@login_required
@staff_member_required
def add_course(request):
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('view_courses')
    else:
        form = CourseForm()
    return render(request, 'attendance/add_course.html', {'form': form})

@login_required
@staff_member_required
def delete_course(request, id):
    course = Course.objects.get(id=id)
    course.delete()
    return redirect('view_courses')

@login_required
@staff_member_required
def view_courses(request):
    courses = Course.objects.all()
    return render(request, 'attendance/view_courses.html', {'courses': courses})

@login_required
@staff_member_required
def add_lecturer(request):
    if request.method == 'POST':
        form = LecturerForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('view_lecturers')
    else:
        form = LecturerForm()

    return render(request, 'attendance/add_lecturer.html', {'form': form})

@login_required
@staff_member_required
def delete_lecturer(request, id):
    lecturer = Lecturer.objects.get(id=id)
    lecturer.user.delete()   # deletes linked user too
    return redirect('view_lecturers')

@login_required
@staff_member_required
def view_lecturers(request):
    lecturers = Lecturer.objects.all()
    return render(request, 'attendance/view_lecturers.html', {'lecturers': lecturers})

@login_required
@staff_member_required
def attendance_reports(request):

    programmes = Programme.objects.all()

    context = {
        'programmes': programmes
    }

    return render(request, 'attendance/admin_reports.html', context)


@login_required
@staff_member_required
def programme_report(request, programme_id):

    programme = get_object_or_404(Programme, id=programme_id)

    courses = Course.objects.filter(programme=programme)

    course_reports = []

    for course in courses:

        sessions = AttendanceSession.objects.filter(course=course).count()

        students = Student.objects.filter(programme=programme)

        total_students = students.count()

        present_count = Attendance.objects.filter(
            session__course=course,
            status='Present'
        ).count()

        total_possible = total_students * sessions if sessions > 0 else 0

        if total_possible > 0:
            attendance_rate = (present_count / total_possible) * 100
        else:
            attendance_rate = 0

        course_reports.append({
            "course": course,
            "sessions": sessions,
            "attendance_rate": round(attendance_rate, 2)
        })

    context = {
        "programme": programme,
        "course_reports": course_reports
    }

    return render(request, 'attendance/programme_report.html', context)
