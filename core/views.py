from django.core.exceptions import ValidationError
from .forms import DataImportForm
from .import_data import (
    import_departments,
    import_employees,
    import_permissions,
    import_role_policies,
    import_permission_assignments,
    import_activity_logs
)
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db import transaction
from .models import ActivityLog
from .forms import AssignPermissionForm
from .models import EmployeePermission, RolePermission
from datetime import date
from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from .models import Employee, Department, Permission
from .audit import run_audit


@staff_member_required(login_url='login')
def dashboard(request):
    findings = run_audit()

    critical = 0
    high = 0
    medium = 0
    low = 0

    for item in findings:
        if item['severity'] == 'Critical':
            critical += 1
        elif item['severity'] == 'High':
            high += 1
        elif item['severity'] == 'Medium':
            medium += 1
        else:
            low += 1

    context = {
        'total_employees': Employee.objects.count(),
        'active_accounts': Employee.objects.filter(account_active=True).count(),
        'total_departments': Department.objects.count(),
        'total_permissions': Permission.objects.count(),
        'total_findings': len(findings),
        'critical': critical,
        'high': high,
        'medium': medium,
        'low': low,
        'findings': findings
    }

    return render(request, 'dashboard.html', context)


@staff_member_required(login_url='login')
def employees(request):

    employee_list = Employee.objects.all().order_by('name')

    context = {
        'employees': employee_list,
        'departments': Department.objects.all(),
        'roles': Employee.ROLE_CHOICES,
        'statuses': Employee.STATUS_CHOICES,
        'employee_count': employee_list.count()
    }

    return render(request, 'employees.html', context)

@staff_member_required(login_url='login')
def permissions(request):

    assignments = EmployeePermission.objects.select_related(
        'employee',
        'permission',
        'employee__department',
        'permission__department'
    ).order_by('employee__name')

    records = []

    for item in assignments:

        approved = RolePermission.objects.filter(
            role=item.employee.role,
            department=item.employee.department,
            permission=item.permission
        ).exists()

        expired = (
            item.expiry_date is not None
            and item.expiry_date < date.today()
        )

        records.append({
            'assignment': item,
            'approved': approved,
            'expired': expired
        })

    context = {
        'records': records,
        'employees': Employee.objects.all().order_by('name'),
        'total_assignments': assignments.count(),
        'active_assignments': assignments.filter(is_active=True).count()
    }

    return render(request, 'permissions.html', context)

@staff_member_required(login_url='login')
def assign_permission(request):

    if request.method == 'POST':

        form = AssignPermissionForm(request.POST)

        if form.is_valid():

            employee = form.cleaned_data['employee']
            permission = form.cleaned_data['permission']
            expiry = form.cleaned_data['expiry_date']

            with transaction.atomic():

                existing = EmployeePermission.objects.filter(
                    employee=employee,
                    permission=permission,
                    is_active=True
                ).exists()

                if employee.status != 'Active' or not employee.account_active:

                    form.add_error(
                        'employee',
                        'This employee does not have an active account.'
                    )

                elif existing:

                    form.add_error(
                        'permission',
                        'This permission is already assigned.'
                    )

                else:

                    EmployeePermission.objects.create(
                        employee=employee,
                        permission=permission,
                        expiry_date=expiry,
                        is_active=True
                    )

                    ActivityLog.objects.create(
                        employee=employee,
                        action=f"{permission.name} assigned by {request.user.username}"[:200]
                    )

                    messages.success(
                        request,
                        'Permission assigned successfully.'
                    )

                    return redirect('permissions')

    else:

        form = AssignPermissionForm()

    return render(
        request,
        'assign_permission.html',
        {'form': form}
    )

@staff_member_required(login_url='login')
@require_POST
def revoke_permission(request, assignment_id):

    with transaction.atomic():

        assignment = get_object_or_404(
            EmployeePermission,
            id=assignment_id
        )

        if assignment.is_active:

            assignment.is_active = False
            assignment.save(update_fields=['is_active'])

            ActivityLog.objects.create(
                employee=assignment.employee,
                action=f"{assignment.permission.name} revoked by {request.user.username}"[:200]
            )

            messages.success(
                request,
                'Permission revoked successfully.'
            )

        else:

            messages.error(
                request,
                'This permission is already revoked.'
            )

    return redirect('permissions')

@staff_member_required(login_url='login')
def permission_matrix(request):

    departments = Department.objects.all().order_by('name')

    selected_id = request.GET.get('department')

    if selected_id:
        selected_department = get_object_or_404(
            Department,
            id=selected_id
        )
    else:
        selected_department = departments.first()

    roles = Employee.ROLE_CHOICES

    matrix = []

    if selected_department:

        permissions = Permission.objects.filter(
            department=selected_department
        ).order_by('name')

        for permission in permissions:

            role_access = []

            for value, label in roles:

                allowed = RolePermission.objects.filter(
                    department=selected_department,
                    role=value,
                    permission=permission
                ).exists()

                role_access.append({
                    'role': label,
                    'allowed': allowed
                })

            matrix.append({
                'permission': permission,
                'role_access': role_access
            })

    context = {
        'departments': departments,
        'selected_department': selected_department,
        'roles': roles,
        'matrix': matrix
    }

    return render(request, 'permission_matrix.html', context)

@staff_member_required(login_url='login')
def security_audit(request):

    findings = run_audit()

    detection_types = sorted(set(
        item['type'] for item in findings
    ))

    context = {
        'findings': findings,
        'total_findings': len(findings),
        'detection_types': detection_types
    }

    return render(request, 'security_audit.html', context)

@staff_member_required(login_url='login')
def activity_logs(request):

    logs = ActivityLog.objects.select_related(
        'employee'
    ).order_by('-timestamp', '-id')

    context = {
        'logs': logs,
        'total_logs': logs.count(),
        'employees': Employee.objects.all().order_by('name')
    }

    return render(request, 'activity_logs.html', context)
def login_view(request):

    if request.user.is_authenticated and request.user.is_staff:
        return redirect('dashboard')

    error = None

    if request.method == 'POST':

        username = request.POST.get('username', '')
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None and user.is_staff:

            login(request, user)

            return redirect('dashboard')

        else:

            error = "Invalid credentials or unauthorized account."

    return render(request, 'login.html', {
        'error': error
    })


@require_POST
def logout_view(request):

    logout(request)

    return redirect('login')

@staff_member_required(login_url='login')
def data_import(request):

    result = None
    error = None

    import_functions = {
        'departments': import_departments,
        'employees': import_employees,
        'permissions': import_permissions,
        'role_policies': import_role_policies,
        'permission_assignments': import_permission_assignments,
        'activity_logs': import_activity_logs
    }

    if request.method == 'POST':

        form = DataImportForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            import_type = form.cleaned_data['import_type']
            csv_file = form.cleaned_data['csv_file']

            try:

                selected_function = import_functions[import_type]

                result = selected_function(csv_file)

            except ValidationError as e:

                error = "; ".join(e.messages)

    else:

        form = DataImportForm()

    context = {
        'form': form,
        'result': result,
        'error': error
    }

    return render(
        request,
        'data_import.html',
        context
    )   