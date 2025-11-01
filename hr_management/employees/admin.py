from django.contrib import admin
from .models import Department, Position, Employee, Attendance, Leave

admin.site.register(Department)
admin.site.register(Position)
admin.site.register(Employee)
admin.site.register(Attendance)
admin.site.register(Leave)

