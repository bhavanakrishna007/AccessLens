from django.contrib import admin
from .models import Department, Employee, Permission
from .models import RolePermission, EmployeePermission, ActivityLog


class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('name', 'department', 'role', 'status', 'account_active')
    list_filter = ('department', 'role', 'status')
    search_fields = ('name', 'email')


admin.site.register(Employee, EmployeeAdmin)
admin.site.register(Department)
admin.site.register(Permission)
admin.site.register(RolePermission)
admin.site.register(EmployeePermission)
admin.site.register(ActivityLog)
admin.site.site_header = "AccessLens Administration"
admin.site.site_title = "AccessLens"
admin.site.index_title = "Administration"