
from datetime import date
from .models import Employee, EmployeePermission, RolePermission, ActivityLog


# Detect former employees with active accounts
def check_orphaned_accounts():
    findings = []

    for employee in Employee.objects.all():
        if employee.status != 'Active' and employee.account_active:
            findings.append({
                'employee': employee.name,
                'type': 'Orphaned Account',
                'severity': 'Critical',
                'description': 'Former employee account is still active.',
                'recommendation': 'Disable the employee account.'
            })

    return findings


# Detect permissions outside the approved role
def check_excessive_permissions():
    findings = []

    employees = Employee.objects.filter(
        status='Active',
        account_active=True
    )

    for employee in employees:

        allowed = RolePermission.objects.filter(
            role=employee.role,
            department=employee.department
        ).values_list('permission_id', flat=True)

        assigned = EmployeePermission.objects.filter(
            employee=employee,
            is_active=True
        )

        for item in assigned:
            if item.permission_id not in allowed:
                findings.append({
                    'employee': employee.name,
                    'type': 'Excessive Permission',
                    'severity': item.permission.sensitivity,
                    'description': f'Unapproved permission: {item.permission.name}',
                    'recommendation': 'Review and revoke unnecessary permission.'
                })

    return findings


# Detect retained permissions after department changes
def check_privilege_creep():
    findings = []

    employees = Employee.objects.filter(
        status='Active',
        account_active=True
    )

    for employee in employees:

        changes = ActivityLog.objects.filter(
            employee=employee,
            action__startswith='Department changed from'
        ).order_by('-timestamp')

        change = changes.first()

        if change:
            old_department = change.action.split(' from ')[1].split(' to ')[0]

            permissions = EmployeePermission.objects.filter(
                employee=employee,
                is_active=True,
                permission__department__name=old_department
            )

            allowed = RolePermission.objects.filter(
                department=employee.department,
                role=employee.role
            ).values_list('permission_id', flat=True)

            for item in permissions:
                if item.permission_id not in allowed:
                    findings.append({
                        'employee': employee.name,
                        'type': 'Privilege Creep',
                        'severity': 'High',
                        'description': f'Retained {old_department} permission: {item.permission.name}',
                        'recommendation': 'Review permissions from the previous department.'
                    })

    return findings


# Detect expired temporary permissions
def check_expired_permissions():
    findings = []

    permissions = EmployeePermission.objects.filter(
        is_active=True,
        expiry_date__lt=date.today(),
        employee__account_active=True
    )

    for item in permissions:
        findings.append({
            'employee': item.employee.name,
            'type': 'Expired Permission',
            'severity': 'Medium',
            'description': f'{item.permission.name} expired on {item.expiry_date}.',
            'recommendation': 'Deactivate or renew the expired permission.'
        })

    return findings


# Detect conflicting financial permissions
def check_separation_of_duties():
    findings = []

    employees = Employee.objects.filter(
        status='Active',
        account_active=True
    )

    for employee in employees:

        permissions = EmployeePermission.objects.filter(
            employee=employee,
            is_active=True
        ).values_list('permission__name', flat=True)

        if 'Create Payments' in permissions and 'Approve Payments' in permissions:
            findings.append({
                'employee': employee.name,
                'type': 'Separation of Duties Violation',
                'severity': 'High',
                'description': 'Employee can both create and approve payments.',
                'recommendation': 'Assign payment approval to a separate authorized employee.'
            })

    return findings


# Run all security checks
def run_audit():
    findings = []

    findings.extend(check_orphaned_accounts())
    findings.extend(check_excessive_permissions())
    findings.extend(check_privilege_creep())
    findings.extend(check_expired_permissions())
    findings.extend(check_separation_of_duties())

    return findings
