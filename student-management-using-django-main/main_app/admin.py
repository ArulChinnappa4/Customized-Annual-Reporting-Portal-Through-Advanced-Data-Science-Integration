from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import *

# Custom User model
class UserModel(UserAdmin):
    ordering = ('email',)

# Register models
admin.site.register(CustomUser, UserModel)
admin.site.register(Staff)
admin.site.register(Student)
admin.site.register(Course)
admin.site.register(Subject)
admin.site.register(Session)

# Register Event with custom admin
@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'start', 'end', 'created_at')
    search_fields = ('title',)

# Register Academic Calendar model
@admin.register(AcademicCalendarFile)
class AcademicCalendarFileAdmin(admin.ModelAdmin):
    list_display = ('sem_name', 'year', 'sem_start', 'sem_end', 'uploaded_at', 'parsed')
    readonly_fields = ('uploaded_at',)
