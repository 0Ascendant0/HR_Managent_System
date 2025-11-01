from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from django.shortcuts import redirect

def home(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('employees:dashboard')
        else:
            return redirect('employees:employee_dashboard')
    else:
        return redirect('login')

class CustomLoginView(auth_views.LoginView):
    template_name = 'registration/login.html'
    
    def get_success_url(self):
        if self.request.user.is_staff:
            return '/employees/dashboard/'
        else:
            return '/employees/my/dashboard/'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('accounts/login/', CustomLoginView.as_view(), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('employees/', include('employees.urls')),
    path('payroll/', include('payroll.urls')),
]
