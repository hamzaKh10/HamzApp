from django.contrib import admin
from .models import Faculty, Job, Campus, Person, Student, Employee, Post

# Register your models here so you can manage them in the Admin Panel
admin.site.register(Faculty)
admin.site.register(Job)
admin.site.register(Campus)
admin.site.register(Person)
admin.site.register(Student)
admin.site.register(Employee)
admin.site.register(Post)
