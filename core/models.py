from django.db import models
from django.contrib.auth.models import User

# --- SETUP MODELS ---
class Job(models.Model):
    title = models.CharField(max_length=100)
    def __str__(self): return self.title

class Campus(models.Model):
    name = models.CharField(max_length=100)
    address = models.CharField(max_length=200)
    def __str__(self): return self.name

class Faculty(models.Model):
    name = models.CharField(max_length=100)
    def __str__(self): return self.name

# --- PEOPLE MODELS ---
class Person(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField()
    password = models.CharField(max_length=128, null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    registration_number = models.CharField(max_length=20, unique=True)
    
    friends = models.ManyToManyField('self', blank=True)

    def __str__(self): return f"{self.first_name} {self.last_name}"
    def get_full_name(self): return f"{self.first_name} {self.last_name}".strip()
    
    # 3. GET FIELD/PROFESSION (For Home Page)
    def get_profession(self):
        if hasattr(self, 'student'):
            return self.student.cursus
        elif hasattr(self, 'employee'):
            return self.employee.job.title if self.employee.job else "Employee"
        return "Member"

class Student(Person):
    year = models.IntegerField(default=1)
    cursus = models.CharField(max_length=100) 
    faculty = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True)

class Employee(Person):
    office = models.CharField(max_length=50)
    job = models.ForeignKey(Job, on_delete=models.SET_NULL, null=True)
    campus = models.ForeignKey(Campus, on_delete=models.SET_NULL, null=True)
    faculty = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True)

# --- SOCIAL FEED MODELS ---

class Post(models.Model):
    author = models.ForeignKey('Person', on_delete=models.CASCADE, related_name='posts')
    content = models.TextField()
    publication_date = models.DateTimeField(auto_now_add=True)

    def __str__(self): return f"Post by {self.author.first_name}"
