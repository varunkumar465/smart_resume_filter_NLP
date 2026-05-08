from django.urls import path
from . import views

urlpatterns = [
    path('', views.results_view, name='results'),
]