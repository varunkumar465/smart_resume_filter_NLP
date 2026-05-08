from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('results/', views.results, name='results'),
    path('delete/<int:id>/', views.delete_resume, name='delete_resume'),
]
