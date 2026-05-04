from django.db import models
from .utils import encode_face
from django.contrib.auth.models import User
from datetime import date

# Create your models here.
#class Course(models.Model):
#   course_code = models.CharField(max_length=20)
#
 #   def __str__(self):
  #      return self.course_name


class Student(models.Model):
    student_id = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    email = models.EmailField()

    programme = models.ForeignKey('Programme', on_delete=models.CASCADE, null=True, blank=True)

    face_encoding = models.TextField(blank=True, null=True)
    photo = models.ImageField(upload_to='students/', blank=True, null=True)

    def save(self, *args, **kwargs):

        # Save first so image exists
        super().save(*args, **kwargs)

        if self.photo:
            image_path = self.photo.path
            encoding = encode_face(image_path)

            if encoding is not None:
                self.face_encoding = encoding
                super().save(update_fields=['face_encoding'])

    def __str__(self):
        return self.name


class Lecturer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15, blank=True)
    department = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class Programme(models.Model):
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20)

    def __str__(self):
        return f"{self.code} - {self.name}"

class Course(models.Model):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=200)

    programme = models.ForeignKey(
        Programme,
        on_delete=models.CASCADE,
        null=True,
        blank=True
        #related_name="courses"
    )

    lecturer = models.ForeignKey(
        'Lecturer',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    def __str__(self):
        return f"{self.code} - {self.name}"


class AttendanceSession(models.Model):
    course = models.ForeignKey('Course', on_delete=models.CASCADE)
    lecturer = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField(auto_now_add=True)
    start_time = models.TimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.course.code} - {self.date}"



class Attendance(models.Model):

    session = models.ForeignKey(
        AttendanceSession,
        on_delete=models.CASCADE,
        related_name='attendance_records',
        null=True,
        blank=True
    )

    student = models.ForeignKey(Student, on_delete=models.CASCADE)

    status = models.CharField(
        max_length=10,
        choices=[('Present', 'Present'), ('Absent', 'Absent')]
    )

    time_marked = models.TimeField(auto_now_add=True)

    class Meta:
        unique_together = ('session', 'student')

    def __str__(self):
        # Safe student name
        student_name = self.student.name if self.student else "No Student"

        # Safe session/course
        if self.session and self.session.course:
            course_code = self.session.course.code
        else:
            course_code = "No Course"

        return f"{student_name} - {course_code}"
