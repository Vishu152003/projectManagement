from datetime import datetime ,date
from datetime import timedelta
from django.utils import timezone
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse,JsonResponse
from .models import Student, Project, Task
from django.contrib import messages
import json

def home(request):
    return HttpResponse("Projects App Working")


def register(request):
    if request.method == "POST":
        form_type = request.POST.get('form_type')

        if form_type == "register":
            name = request.POST.get('name')
            email = request.POST.get('email')
            enrollment = request.POST.get('enrollment')
            password = request.POST.get('password')

            student = Student.objects.create(
                name=name,
                email=email,
                enrollment=enrollment,
                password=password
            )
            request.session['student_id'] = student.id
            return redirect('dashboard')

        elif form_type == "login":
            login_id = request.POST.get('login_id')
            password = request.POST.get('login_password')

            try:
                student = Student.objects.get(
                    enrollment=login_id,
                    password=password
                )
                request.session['student_id'] = student.id
                return redirect('dashboard')
            except Student.DoesNotExist:
                messages.error(request, "Invalid login credentials")
                return redirect('register')

    return render(request, "project/register.html")

def dashboard(request):
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('register')

    student = Student.objects.get(id=student_id)
    projects = Project.objects.filter(student=student)
    tasks = Task.objects.filter(project__student=student)

    total_tasks = tasks.count()
    completed_tasks = tasks.filter(is_completed=True).count()
    pending_tasks = total_tasks - completed_tasks

    # Overall completion rate
    completion_rate = int((completed_tasks / total_tasks) * 100) if total_tasks else 0

    # Weekly / Monthly progress percentages
    # today = date.today()
    # current_week = datetime.now().isocalendar()[1]
    # weekly_tasks = tasks.filter(deadline__week=current_week).count()
    # weekly_tasks_percentage = int((weekly_tasks / total_tasks) * 100) if total_tasks else 0

    today = timezone.now().date()
    start_week = today - timedelta(days=today.weekday())
    end_week = start_week + timedelta(days=6)

    weekly_tasks = tasks.filter(
    deadline__gte=start_week,
    deadline__lte=end_week
).count()
    
    weekly_tasks_percentage = int((weekly_tasks / total_tasks) * 100) if total_tasks else 0
    monthly_projects = projects.filter(deadline__month=today.month).count()
    total_projects = projects.count()
    monthly_projects_percentage = int((monthly_projects / total_projects) * 100) if total_projects else 0
    
    # Count completed projects
    completed_projects = projects.filter(status="Completed").count()

    context = {
        "student": student,
        "total_projects": total_projects,
        "active_projects": projects.exclude(status="Completed").count(),
        "completed_projects": completed_projects,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "recent_projects": projects.order_by('-id')[:5],
        "completion_percentage": completion_rate,
        "weekly_tasks": weekly_tasks,
        "weekly_tasks_percentage": weekly_tasks_percentage,
        "monthly_projects": monthly_projects,
        "monthly_projects_percentage": monthly_projects_percentage,
    }
    return render(request, "project/dashboard.html", context)







def project_list(request):
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('register')
    student = Student.objects.get(id=student_id)
    projects = Project.objects.filter(student=student)
    return render(request, "project/project_list.html", {"projects": projects, "student": student})

def create_project(request):
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('register')

    student = Student.objects.get(id=student_id)

    if request.method == "POST":
        Project.objects.create(
            student=student,
            title=request.POST.get('title'),
            description=request.POST.get('description')
        )
        return redirect('project_list')

    return render(request, "project/create_project.html")


def create_task(request, project_id):
    project = Project.objects.get(id=project_id)

    if request.method == "POST":
        Task.objects.create(
            project=project,
            title=request.POST.get('title'),
            description=request.POST.get('description'),
            deadline=request.POST.get('deadline'),  # ✅ correct
            priority=request.POST.get('priority')   # ✅ now matches model
        )
        return redirect('project_details', project_id=project.id)

    return render(request, "project/create_task.html", {
        "project": project
    })

def edit_task(request, id):
    task = get_object_or_404(Task, id=id)
    project = task.project

    if request.method == 'POST':
        task.title = request.POST.get('title')
        task.description = request.POST.get('description')
        task.deadline = request.POST.get('deadline')
        task.is_completed = request.POST.get('is_completed') == 'on'
        task.priority = request.POST.get('priority')
        task.save()
        return redirect('project_details', project_id=project.id)  # ✅ Correct

    return render(request, 'project/edit_task.html', {'task': task, 'project': project})


def profile(request):
    student_id = request.session.get('student_id')
    if not student_id:
        return JsonResponse({"success": False, "error": "Not logged in"}, status=401)

    student = Student.objects.get(id=student_id)

    if request.method == "POST":
        try:
            student.name = request.POST.get('name', student.name)
            student.email = request.POST.get('email', student.email)
            student.phone = request.POST.get('phone', student.phone)
            student.department = request.POST.get('department', student.department)
            student.year = request.POST.get('year', student.year)
            student.bio = request.POST.get('bio', student.bio)
            student.email_notifications = request.POST.get('email_notifications') == 'on'
            
            # Skills as JSON list
            skills_str = request.POST.get('skills', '[]')
            try:
                student.skills = json.loads(skills_str)
            except json.JSONDecodeError:
                student.skills = []
            
            # Avatar upload
            if 'avatar' in request.FILES:
                student.avatar = request.FILES['avatar']
            
            student.save()
            
            data = {
                "success": True,
                "message": "Profile updated successfully",
                "student": {
                    "name": student.name,
                    "email": student.email,
                    "phone": student.phone or "Not provided",
                    "department": student.department or "Not specified",
                    "year": student.year or "Not specified",
                    "skills": student.skills,
                }
            }
            return JsonResponse(data)
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=400)

    # Add real activity data (for GET)
    recent_projects = student.project_set.order_by('-id')[:5]
    recent_tasks = Task.objects.filter(project__student=student).order_by('-created_at')[:5]
    total_projects = student.project_set.count()
    completed_projects = student.project_set.filter(status="Completed").count()
    
    context = {
        "student": student,
        "recent_projects": recent_projects,
        "recent_tasks": recent_tasks,
        "total_projects": total_projects,
        "completed_projects": completed_projects,
    }
    return render(request, "project/profile.html", context)

def logout_view(request):
    request.session.flush()
    messages.success(request, "You have successfully logged out!")
    return redirect('register')


def edit_project(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    categories = ['Web', 'Mobile', 'AI']  # Example categories
    priorities = ['Low', 'Medium', 'High']
    statuses = ['Not Started', 'In Progress', 'Completed']

    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        category = request.POST.get('category')
        priority = request.POST.get('priority')
        status = request.POST.get('status')
        deadline = request.POST.get('deadline')

        # Validation (simple example)
        if title and category and priority and status:
            project.title = title
            project.description = description
            project.category = category
            project.priority = priority
            project.status = status
            project.deadline = deadline
            project.save()
            messages.success(request, "Project updated successfully!")
            return redirect('project_details', project_id=project.id)
        else:
            messages.error(request, "Please fill all required fields.")

    context = {
        'project': project,
        'categories': categories,
        'priorities': priorities,
        'statuses': statuses
    }
    return render(request, 'project/edit_project.html', context)


def delete_project(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    project.delete()
    return redirect('dashboard')  

def delete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    project = task.project.id
    task.delete()
    # return redirect('project_details', project_id=project_id)
    return redirect('project_details', project_id=task.project.id)

def toggle_task(request, task_id):
    if request.method == 'POST':
        task = get_object_or_404(Task, id=task_id)
        task.is_completed = not task.is_completed
        task.save()

        total_tasks = Task.objects.filter(project=task.project).count()
        completed_tasks = Task.objects.filter(project=task.project, is_completed=True).count()
        pending_tasks = total_tasks - completed_tasks
        completion_percentage = int((completed_tasks / total_tasks) * 100) if total_tasks else 0

        return JsonResponse({
            'success': True,
            'completed_tasks': completed_tasks,
            'total_tasks': total_tasks,
            'pending_tasks': pending_tasks,
            'completion_percentage': completion_percentage
        })
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)



def add_team_member(request, project_id):
    if request.method == 'POST':
        project = get_object_or_404(Project, id=project_id)
        data = json.loads(request.body)
        
        # Create and save team member
        member = TeamMember.objects.create(
            project=project,
            name=data['name'],
            email=data['email'],
            role=data['role']
        )
        
        return JsonResponse({'success': True, 'member_id': member.id})
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

def project_details(request, project_id):
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('register')

    student = Student.objects.get(id=student_id)
    project = get_object_or_404(Project, id=project_id, student=student)
    tasks = Task.objects.filter(project=project)

    total_tasks = tasks.count()
    completed_tasks = tasks.filter(is_completed=True).count()
    pending_tasks = total_tasks - completed_tasks

    # ✅ SOLUTION 3 APPLIED HERE
    if project.status == "Completed":
        completion_percentage = 100
    elif total_tasks > 0:
        completion_percentage = int((completed_tasks / total_tasks) * 100)
    else:
        completion_percentage = 0

    return render(request, 'project/project_details.html', {
        'project': project,
        'tasks': tasks,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'pending_tasks': pending_tasks,
        'completion_percentage': completion_percentage,
        'student': student
    })

# def project_details(request, project_id):
#     student_id = request.session.get('student_id')
#     if not student_id:
#         return redirect('register')

#     student = Student.objects.get(id=student_id)
#     project = get_object_or_404(Project, id=project_id, student=student)
#     tasks = Task.objects.filter(project=project)

#     # Calculate task statistics
#     total_tasks = tasks.count()
#     completed_tasks = tasks.filter(is_completed=True).count()
#     pending_tasks = total_tasks - completed_tasks

#     # Calculate completion percentage
#     if project.status == "Completed":
#         completion_percentage = 100
#     elif total_tasks > 0:
#         completion_percentage = int((completed_tasks / total_tasks) * 100)
#     else:
#         completion_percentage = 0

#     # Calculate weekly tasks
#     from datetime import datetime, timedelta
#     today = datetime.now().date()
#     week_start = today - timedelta(days=today.weekday())  # Start of current week (Monday)
#     week_end = week_start + timedelta(days=6)  # End of current week (Sunday)
    
#     weekly_tasks = tasks.filter(
#         created_at__date__range=[week_start, week_end]
#     ).count()
    
#     # Calculate weekly tasks percentage (arbitrary scaling for visual effect)
#     weekly_tasks_percentage = min(weekly_tasks * 10, 100)  # Scale by 10, cap at 100%

#     # Calculate monthly projects
#     month_start = today.replace(day=1)
#     monthly_projects = Project.objects.filter(
#         student=student,
#         created_at__date__gte=month_start
#     ).count()
    
#     # Calculate monthly projects percentage (arbitrary scaling for visual effect)
#     monthly_projects_percentage = min(monthly_projects * 20, 100)  # Scale by 20, cap at 100%

#     return render(request, 'project/project_details.html', {
#         'project': project,
#         'tasks': tasks,
#         'total_tasks': total_tasks,
#         'completed_tasks': completed_tasks,
#         'pending_tasks': pending_tasks,
#         'completion_percentage': completion_percentage,
#         'weekly_tasks': weekly_tasks,
#         'weekly_tasks_percentage': weekly_tasks_percentage,
#         'monthly_projects': monthly_projects,
#         'monthly_projects_percentage': monthly_projects_percentage,
#         'student': student
#     })



