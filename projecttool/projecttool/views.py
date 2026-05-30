from django.shortcuts import render 
from django.http import HttpResponse

def home(request):
     return HttpResponse("Projects App Working") # Create your views here.
  
