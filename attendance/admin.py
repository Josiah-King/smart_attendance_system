from django.contrib import admin
from .models import Lecturer
from .models import Course

# Register your models here.
from .models import Student, Attendance#, Course

admin.site.register(Student)
admin.site.register(Attendance)
#admin.site.register(Course)
admin.site.register(Lecturer)
admin.site.register(Course)
