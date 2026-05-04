from django import forms
from .models import Student
from .models import Course, Lecturer, Programme
from django.contrib.auth.models import User


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['student_id', 'name', 'email', 'programme', 'photo']


class ProgrammeForm(forms.ModelForm):
    class Meta:
        model = Programme
        fields = ['code', 'name']
        widgets = {
            'code': forms.TextInput(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
        }

class CourseForm(forms.ModelForm):

    class Meta:
        model = Course
        fields = ['code','name','programme','lecturer']

        widgets = {
            'code': forms.TextInput(attrs={'class':'form-control'}),
            'name': forms.TextInput(attrs={'class':'form-control'}),
            'programme': forms.Select(attrs={'class':'form-control'}),
            'lecturer': forms.Select(attrs={'class':'form-control'}),
        }

class LecturerForm(forms.ModelForm):
    username = forms.CharField()
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = Lecturer
        fields = ['department', 'phone']

    def save(self, commit=True):
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            email=self.cleaned_data['email'],
            password=self.cleaned_data['password']
        )
        user.is_staff = False
        user.save()

        lecturer = super().save(commit=False)
        lecturer.user = user

        if commit:
            lecturer.save()

        return lecturer
    