from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login as auth_login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from datetime import datetime
# MAKE SURE TO IMPORT 'Post' HERE
from .models import Person, Student, Employee, Job, Campus, Faculty, Post

# --- AUTH VIEWS ---
def register_view(request):
    all_faculties = Faculty.objects.all()
    if not all_faculties:
        ump_schools = ["FSO", "FSJES", "FLSH", "ENSA", "EST", "ENCG", "FMPO"]
        for name in ump_schools: Faculty.objects.create(name=name) 
        all_faculties = Faculty.objects.all()

    all_jobs = Job.objects.all()
    if not all_jobs:
        default_jobs = ["Professor", "Administrator", "Technician", "Secretary", "Dean", "Staff"]
        for title in default_jobs: Job.objects.create(title=title)
        all_jobs = Job.objects.all()

    if request.method == 'POST':
        try:
            role = request.POST.get('role')
            email = request.POST.get('email')
            password = request.POST.get('password')
            first_name = request.POST.get('first_name')
            last_name = request.POST.get('last_name')
            phone = request.POST.get('phone')
            birth_date_str = request.POST.get('birth_date')

            try:
                valid_date = datetime.strptime(birth_date_str, "%Y-%m-%d").date()
                if valid_date.year < 1900 or valid_date.year > datetime.now().year:
                    raise ValueError("Invalid Year")
            except ValueError:
                messages.error(request, "Invalid Date.")
                return render(request, 'signup.html', {'faculties': all_faculties, 'jobs': all_jobs})

            if User.objects.filter(username=email).exists():
                messages.error(request, "This email is already registered.")
                return render(request, 'signup.html', {'faculties': all_faculties, 'jobs': all_jobs})

            # --- CAPTURE DATA ---
            selected_faculty_id = request.POST.get('faculty')
            faculty_obj = Faculty.objects.get(id=selected_faculty_id) if selected_faculty_id else Faculty.objects.first()
            cursus_text = request.POST.get('cursus_text')
            office_text = request.POST.get('office')
            selected_job_id = request.POST.get('job')
            job_obj = Job.objects.get(id=selected_job_id) if selected_job_id else Job.objects.first()
            default_campus = Campus.objects.first() or Campus.objects.create(name="Main Campus", address="Oujda")

            user = User.objects.create_user(username=email, email=email, password=password)

            if role == 'student':
                Student.objects.create(
                    user=user, first_name=first_name, last_name=last_name, 
                    email=email, password=password, phone=phone, birth_date=valid_date,
                    registration_number=f"STU-{user.id}", 
                    year=request.POST.get('year', 1), 
                    cursus=cursus_text,
                    faculty=faculty_obj
                )
            else:
                Employee.objects.create(
                    user=user, first_name=first_name, last_name=last_name, 
                    email=email, password=password, phone=phone, birth_date=valid_date,
                    registration_number=f"EMP-{user.id}", 
                    office=office_text, 
                    job=job_obj,
                    campus=default_campus,
                    faculty=faculty_obj
                )
            
            auth_login(request, user)
            return redirect('home')

        except Exception as e:
            if 'user' in locals(): user.delete()
            print(f"Signup Error: {e}")
            messages.error(request, f"Error: {e}")
            return render(request, 'signup.html', {'faculties': all_faculties, 'jobs': all_jobs})

    return render(request, 'signup.html', {'faculties': all_faculties, 'jobs': all_jobs})

def login_view(request):
    if request.method == 'POST':
        user = authenticate(username=request.POST.get('username'), password=request.POST.get('password'))
        if user:
            auth_login(request, user)
            return redirect('home')
        messages.error(request, "Invalid credentials")
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def home_view(request):
    try:
        person = request.user.profile
    except:
        logout(request)
        return redirect('login')
    
    # --- POST CREATION (FEED) ---
    if request.method == 'POST' and 'content' in request.POST:
        content = request.POST.get('content')
        if content.strip():
            Post.objects.create(content=content, author=person)
        return redirect('home')

    friends_ids = person.friends.values_list('id', flat=True)
    
    # --- FEED FETCHING ---
    # CHANGED: Use 'Post' model
    messages_feed = Post.objects.filter(
        Q(author=person) | Q(author__id__in=friends_ids)
    ).order_by('-publication_date')
    
    friends = person.friends.all()

    return render(request, 'home.html', {
        'person': person,
        'messages_feed': messages_feed,
        'friends': friends
    })

@login_required
def profile_view(request):
    person = request.user.profile
    return render(request, 'profile.html', {'person': person, 'friends': person.friends.all()})

@login_required
def edit_profile_view(request):
    person = request.user.profile
    faculties = Faculty.objects.all()
    if request.method == 'POST':
        person.first_name = request.POST.get('first_name')
        person.last_name = request.POST.get('last_name')
        person.phone = request.POST.get('phone')
        person.save()
        faculty_id = request.POST.get('faculty')
        faculty_obj = Faculty.objects.filter(id=faculty_id).first() if faculty_id else None
        if hasattr(person, 'student'):
            person.student.year = request.POST.get('year')
            cursus_val = request.POST.get('cursus')
            if cursus_val:
                person.student.cursus = cursus_val
            if faculty_obj:
                person.student.faculty = faculty_obj
            person.student.save()
        elif hasattr(person, 'employee'):
            office_val = request.POST.get('office')
            if office_val is not None:
                person.employee.office = office_val
            if faculty_obj:
                person.employee.faculty = faculty_obj
            person.employee.save()
        return redirect('profile')
    return render(request, 'edit_profile.html', {'person': person, 'faculties': faculties})

@login_required
def public_profile_view(request, person_id):
    target = get_object_or_404(Person, id=person_id)
    me = request.user.profile
    is_friend = target in me.friends.all()
    posts = Post.objects.filter(author=target).order_by('-publication_date')
    return render(request, 'public_profile.html', {
        'target': target,
        'is_student': hasattr(target, 'student'),
        'is_friend': is_friend,
        'posts': posts
    })

@login_required
def add_friend_page(request):
    me = request.user.profile
    friends_ids = list(me.friends.values_list('id', flat=True))
    people = Person.objects.exclude(id=me.id)
    return render(request, 'add_friend.html', {
        'people': people,
        'friends_ids': friends_ids
    })

@login_required
def send_invitation(request, person_id):
    target = get_object_or_404(Person, id=person_id)
    me = request.user.profile
    if target != me:
        me.friends.add(target)
        target.friends.add(me)
    return redirect('public_profile', person_id=person_id)

@login_required
def remove_friend(request, person_id):
    friend = get_object_or_404(Person, id=person_id)
    me = request.user.profile
    me.friends.remove(friend)
    friend.friends.remove(me)
    return redirect('profile')

@login_required
def search_friends_api(request):
    query = request.GET.get('q', '')
    if query:
        results = Person.objects.filter(
            Q(first_name__icontains=query) | Q(last_name__icontains=query)
        ).exclude(id=request.user.profile.id)[:5]
        data = [{"id": r.id, "name": f"{r.first_name} {r.last_name}", "profile_url": f"/profile/{r.id}/"} for r in results]
        return JsonResponse({"results": data})
    return JsonResponse({"results": []})



