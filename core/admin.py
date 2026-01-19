from django.contrib import admin
from .models import Faculty, Job, Campus, Person, Student, Employee, Post

# Register your models here so you can manage them in the Admin Panel
admin.site.register(Faculty)
admin.site.register(Job)
admin.site.register(Campus)
admin.site.register(Post)

@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    list_display = ('id', 'get_full_name', 'email', 'registration_number', 'password')
    search_fields = ('first_name', 'last_name', 'email', 'registration_number')

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('id', 'get_full_name', 'email', 'registration_number', 'password', 'year', 'cursus')
    search_fields = ('first_name', 'last_name', 'email', 'registration_number')

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('id', 'get_full_name', 'email', 'registration_number', 'password', 'office')
    search_fields = ('first_name', 'last_name', 'email', 'registration_number')
