from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('visits/new/', views.create_visit, name='create_visit'),
    path('visits/<int:visit_id>/respond/', views.respond_to_visit, name='respond_to_visit'),
    path('visits/<int:visit_id>/check-in/', views.check_in, name='check_in'),
    path('visits/<int:visit_id>/check-out/', views.check_out, name='check_out'),
    path('supervisor/search/', views.supervisor_search, name='supervisor_search'),
]
