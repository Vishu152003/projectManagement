from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.register, name='register'),
    path('dashboard/',views.dashboard,name='dashboard'), 
    path('projects/', views.project_list, name='project_list'),
    # path('projects/<int:id>/', views.project_details, name='project_details'),
    path('projects/<int:project_id>/', views.project_details, name='project_details'),


    path('create-project/', views.create_project, name='create_project'),

    path('task/create/<int:project_id>/', views.create_task, name='create_task'),
    path('task/edit/<int:id>/'  , views.edit_task, name='edit_task'),

    path('profile/', views.profile, name='profile'),
    path('logout/', views.logout_view, name='logout'),
    path('projects/edit/<int:project_id>/', views.edit_project, name='edit_project'),
    path('project/delete/<int:project_id>/', views.delete_project, name='delete_project'),
    path('task/delete/<int:task_id>/', views.delete_task, name='delete_task'),
    
    path('tasks/<int:task_id>/toggle/', views.toggle_task, name='toggle_task'),

    path('projects/<int:project_id>/add_member/', views.add_team_member, name='add_team_member'),


]
