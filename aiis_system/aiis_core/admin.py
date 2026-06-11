from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from aiis_core.models import UserProfile, Institution, Department, FacultyContact, PlacementOfficer

# Define an inline admin descriptor for UserProfile model
# which acts a bit like a singleton
class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'user_profile'

# Define a new User admin
class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)

# Re-register UserAdmin
admin.site.unregister(User)
admin.site.register(User, UserAdmin)

# Register the other AIIS models
@admin.register(Institution)
class InstitutionAdmin(admin.ModelAdmin):
    list_display = ('college_name', 'district', 'category', 'score', 'maturity', 'priority')
    search_fields = ('college_name', 'district')
    list_filter = ('category', 'maturity', 'priority')

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('department_name', 'institution', 'department_type')
    search_fields = ('department_name', 'institution__college_name')
    list_filter = ('department_type',)

@admin.register(FacultyContact)
class FacultyContactAdmin(admin.ModelAdmin):
    list_display = ('faculty_name', 'designation', 'department', 'institution')
    search_fields = ('faculty_name', 'email', 'institution__college_name')

@admin.register(PlacementOfficer)
class PlacementOfficerAdmin(admin.ModelAdmin):
    list_display = ('officer_name', 'institution', 'email', 'phone_number')
    search_fields = ('officer_name', 'institution__college_name')


