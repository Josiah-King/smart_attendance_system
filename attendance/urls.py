from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    #path('students/', views.students_list, name='students'),
    #path('records/', views.attendance_records, name='records'),
    path('add_student/', views.add_student, name='add_student'),
    path('start/<int:course_id>/', views.start_attendance, name='start_attendance'),
    path('recognize/', views.recognize_face, name='recognize_face'),
    path('redirect/', views.redirect_user, name='redirect_user'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('lecturer-dashboard/', views.lecturer_dashboard, name='lecturer_dashboard'),

    path('add-course/', views.add_course, name='add_course'),
    path('view-courses/', views.view_courses, name='view_courses'),
    path('add-lecturer/', views.add_lecturer, name='add_lecturer'),
    path('view-lecturers/', views.view_lecturers, name='view_lecturers'),
    path('attendance-reports/', views.attendance_reports, name='attendance_reports'),

    path('delete-course/<int:id>/', views.delete_course, name='delete_course'),
    path('delete-lecturer/<int:id>/', views.delete_lecturer, name='delete_lecturer'),

    path('programmes/', views.programmes, name='view_programmes'),
    path('add-programme/', views.add_programme, name='add_programme'),
    path('programme/<int:programme_id>/courses/', views.programme_courses, name='programme_courses'),

    path('students-programmes/', views.students_programmes, name='students_programmes'),
    path('programme-students/<int:programme_id>/', views.programme_students, name='programme_students'),

    path('course-report/<int:course_id>/', views.course_report, name='course_report'),
    path('session-report/<int:session_id>/', views.session_report, name='session_report'),

    path('student-attendance-report/<int:course_id>/', views.student_attendance_report, name='student_attendance_report'),

    path('session-report-pdf/<int:session_id>/', views.session_report_pdf, name='session_report_pdf'),
    path('student-summary-pdf/<int:course_id>/', views.student_summary_pdf, name='student_summary_pdf'),

    path('programme-report/<int:programme_id>/', views.programme_report, name='programme_report'),

    path('sessions/', views.attendance_records, name='sessions'),


]
