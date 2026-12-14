from django.utils import timezone
from django.utils.dateparse import parse_datetime
import csv
import io

from datetime import date

from django.db import transaction
from django.core.exceptions import ValidationError

from .models import (
    Department,
    Employee,
    Permission,
    RolePermission,
    EmployeePermission,
    ActivityLog
)


# Read CSV file

def read_csv(uploaded_file):

    if not uploaded_file.name.lower().endswith('.csv'):
        raise ValidationError("Only CSV files are supported.")

    if uploaded_file.size > 5 * 1024 * 1024:
        raise ValidationError("File size must not exceed 5 MB.")

    try:
        content = uploaded_file.read().decode('utf-8-sig')

    except UnicodeDecodeError:
        raise ValidationError("Please upload a UTF-8 CSV file.")

    reader = csv.DictReader(io.StringIO(content), strict=True)

    if not reader.fieldnames:
        raise ValidationError("CSV file is empty or invalid.")

    if len(reader.fieldnames) != len(set(reader.fieldnames)):
        raise ValidationError("Duplicate CSV columns detected.")

    try:
        rows = list(reader)

    except csv.Error:
        raise ValidationError("Invalid CSV format.")

    if not rows:
        raise ValidationError("CSV file contains no data.")

    for row in rows:

        if None in row or None in row.values():
            raise ValidationError("CSV row has incorrect columns.")

    return reader.fieldnames, rows


# Validate required columns

def validate_columns(headers, required):

    missing = []

    for column in required:

        if column not in headers:
            missing.append(column)

    if missing:
        raise ValidationError(
            "Missing columns: " + ", ".join(missing)
        )


# Convert text into boolean

def parse_boolean(value):

    value = value.strip().lower()

    if value == 'true':
        return True

    elif value == 'false':
        return False

    else:
        raise ValidationError(
            "Boolean values must be True or False."
        )


# Convert text into date

def parse_date(value):

    try:
        return date.fromisoformat(value.strip())

    except ValueError:
        raise ValidationError(
            "Invalid date. Use YYYY-MM-DD format."
        )


# Import departments

@transaction.atomic
def import_departments(uploaded_file):

    headers, rows = read_csv(uploaded_file)

    validate_columns(headers, ['name'])

    created = 0
    skipped = 0

    for number, row in enumerate(rows, start=2):

        name = row['name'].strip()

        if not name or len(name) > 100:
            raise ValidationError(
                f"Row {number}: Invalid department name."
            )

        department, is_created = Department.objects.get_or_create(
            name=name
        )

        if is_created:
            created += 1

        else:
            skipped += 1

    return {
        'created': created,
        'updated': 0,
        'skipped': skipped
    }


# Import employees

@transaction.atomic
def import_employees(uploaded_file):

    headers, rows = read_csv(uploaded_file)

    required = [
        'name',
        'email',
        'department',
        'role',
        'status',
        'account_active',
        'joined_date'
    ]

    validate_columns(headers, required)

    created = 0
    updated = 0
    seen_emails = set()

    for number, row in enumerate(rows, start=2):

        try:

            name = row['name'].strip()
            email = row['email'].strip().lower()
            department_name = row['department'].strip()
            role = row['role'].strip()
            status = row['status'].strip()

            account_active = parse_boolean(
                row['account_active']
            )

            joined_date = parse_date(
                row['joined_date']
            )

            if not name or not email:
                raise ValidationError(
                    "Name and email are required."
                )

            if email in seen_emails:
                raise ValidationError(
                    "Duplicate employee email in CSV."
                )

            seen_emails.add(email)

            if role not in dict(Employee.ROLE_CHOICES):
                raise ValidationError("Invalid employee role.")

            if status not in dict(Employee.STATUS_CHOICES):
                raise ValidationError("Invalid employment status.")

            department = Department.objects.filter(
                name=department_name
            ).first()

            if department is None:
                raise ValidationError(
                    f"Department '{department_name}' does not exist."
                )

            employee = Employee.objects.filter(
                email__iexact=email
            ).first()

            is_created = employee is None

            if is_created:
                employee = Employee(email=email)

            old_department = None
            old_status = None

            if not is_created:
                old_department = employee.department.name
                old_status = employee.status

            employee.name = name
            employee.department = department
            employee.role = role
            employee.status = status
            employee.account_active = account_active
            employee.joined_date = joined_date

            employee.full_clean()
            employee.save()

            if is_created:

                created += 1

                ActivityLog.objects.create(
                    employee=employee,
                    action="Employee imported from CSV"
                )

            else:

                updated += 1

                if old_department != department.name:

                    ActivityLog.objects.create(
                        employee=employee,
                        action=(
                            f"Department changed from "
                            f"{old_department} to {department.name}"
                        )[:200]
                    )

                if old_status != status:

                    ActivityLog.objects.create(
                        employee=employee,
                        action=(
                            f"Employment status changed to {status}"
                        )
                    )

        except ValidationError as error:

            raise ValidationError(
                f"Row {number}: {'; '.join(error.messages)}"
            )

    return {
        'created': created,
        'updated': updated,
        'skipped': 0
    }

# Import permissions

@transaction.atomic
def import_permissions(uploaded_file):

    headers, rows = read_csv(uploaded_file)

    validate_columns(headers, [
        'name',
        'department',
        'sensitivity'
    ])

    created = 0
    updated = 0
    seen_permissions = set()

    for number, row in enumerate(rows, start=2):

        try:

            name = row['name'].strip()
            department_name = row['department'].strip()
            sensitivity = row['sensitivity'].strip()

            if not name:
                raise ValidationError(
                    "Permission name is required."
                )

            if name in seen_permissions:
                raise ValidationError(
                    "Duplicate permission in CSV."
                )

            seen_permissions.add(name)

            if sensitivity not in ['Low', 'Medium', 'High']:
                raise ValidationError(
                    "Invalid sensitivity level."
                )

            department = Department.objects.filter(
                name=department_name
            ).first()

            if department is None:
                raise ValidationError(
                    "Department does not exist."
                )

            permission = Permission.objects.filter(
                name=name
            ).first()

            is_created = permission is None

            if is_created:
                permission = Permission(name=name)

            permission.department = department
            permission.sensitivity = sensitivity

            permission.full_clean()
            permission.save()

            if is_created:
                created += 1

            else:
                updated += 1

        except ValidationError as error:

            raise ValidationError(
                f"Row {number}: {'; '.join(error.messages)}"
            )

    return {
        'created': created,
        'updated': updated,
        'skipped': 0
    }


# Import role policies

@transaction.atomic
def import_role_policies(uploaded_file):

    headers, rows = read_csv(uploaded_file)

    validate_columns(headers, [
        'department',
        'role',
        'permission'
    ])

    created = 0
    skipped = 0

    for number, row in enumerate(rows, start=2):

        try:

            department_name = row['department'].strip()
            role = row['role'].strip()
            permission_name = row['permission'].strip()

            if role not in dict(Employee.ROLE_CHOICES):
                raise ValidationError(
                    "Invalid role."
                )

            department = Department.objects.filter(
                name=department_name
            ).first()

            if department is None:
                raise ValidationError(
                    "Department does not exist."
                )

            permission = Permission.objects.filter(
                name=permission_name
            ).first()

            if permission is None:
                raise ValidationError(
                    "Permission does not exist."
                )

            if permission.department != department:
                raise ValidationError(
                    "Permission belongs to another department."
                )

            policy, is_created = RolePermission.objects.get_or_create(
                department=department,
                role=role,
                permission=permission
            )

            if is_created:
                created += 1

            else:
                skipped += 1

        except ValidationError as error:

            raise ValidationError(
                f"Row {number}: {'; '.join(error.messages)}"
            )

    return {
        'created': created,
        'updated': 0,
        'skipped': skipped
    }

# Import employee permission assignments

@transaction.atomic
def import_permission_assignments(uploaded_file):

    headers, rows = read_csv(uploaded_file)

    validate_columns(headers, [
        'employee_email',
        'permission',
        'expiry_date',
        'is_active'
    ])

    created = 0
    updated = 0
    skipped = 0

    seen_assignments = set()

    for number, row in enumerate(rows, start=2):

        try:

            email = row['employee_email'].strip().lower()
            permission_name = row['permission'].strip()
            expiry = row['expiry_date'].strip()

            is_active = parse_boolean(row['is_active'])

            expiry_date = parse_date(expiry) if expiry else None

            employee = Employee.objects.filter(
                email__iexact=email
            ).first()

            if employee is None:
                raise ValidationError(
                    "Employee does not exist."
                )

            permission = Permission.objects.filter(
                name=permission_name
            ).first()

            if permission is None:
                raise ValidationError(
                    "Permission does not exist."
                )

            key = (employee.id, permission.id)

            if key in seen_assignments:
                raise ValidationError(
                    "Duplicate assignment in CSV."
                )

            seen_assignments.add(key)

            assignment = EmployeePermission.objects.filter(
                employee=employee,
                permission=permission
            ).order_by('-is_active', '-id').first()

            if assignment is None:

                assignment = EmployeePermission(
                    employee=employee,
                    permission=permission,
                    expiry_date=expiry_date,
                    is_active=is_active
                )

                assignment.full_clean()
                assignment.save()

                created += 1

                ActivityLog.objects.create(
                    employee=employee,
                    action=f"CSV imported permission: {permission.name}"[:200]
                )

            elif (
                assignment.expiry_date == expiry_date
                and assignment.is_active == is_active
            ):

                skipped += 1

            else:

                assignment.expiry_date = expiry_date
                assignment.is_active = is_active

                assignment.full_clean()
                assignment.save()

                updated += 1

                ActivityLog.objects.create(
                    employee=employee,
                    action=f"CSV updated permission: {permission.name}"[:200]
                )

        except ValidationError as error:

            raise ValidationError(
                f"Row {number}: {'; '.join(error.messages)}"
            )

    return {
        'created': created,
        'updated': updated,
        'skipped': skipped
    }

# Import activity logs

@transaction.atomic
def import_activity_logs(uploaded_file):

    headers, rows = read_csv(uploaded_file)

    validate_columns(headers, [
        'employee_email',
        'action',
        'timestamp'
    ])

    created = 0
    skipped = 0

    for number, row in enumerate(rows, start=2):

        try:

            email = row['employee_email'].strip().lower()
            action = row['action'].strip()

            employee = Employee.objects.filter(
                email__iexact=email
            ).first()

            if employee is None:
                raise ValidationError(
                    "Employee does not exist."
                )

            if not action or len(action) > 200:
                raise ValidationError(
                    "Action must contain 1 to 200 characters."
                )

            try:
                timestamp = parse_datetime(
                    row['timestamp'].strip()
                )

            except ValueError:
                raise ValidationError("Invalid timestamp.")

            if timestamp is None:
                raise ValidationError(
                    "Invalid timestamp format."
                )

            if timezone.is_naive(timestamp):
                timestamp = timezone.make_aware(timestamp)

            if timestamp > timezone.now():
                raise ValidationError(
                    "Timestamp cannot be in the future."
                )

            existing = ActivityLog.objects.filter(
                employee=employee,
                action=action,
                timestamp=timestamp
            ).exists()

            if existing:

                skipped += 1

            else:

                log = ActivityLog.objects.create(
                    employee=employee,
                    action=action
                )

                ActivityLog.objects.filter(
                    id=log.id
                ).update(timestamp=timestamp)

                created += 1

        except ValidationError as error:

            raise ValidationError(
                f"Row {number}: {'; '.join(error.messages)}"
            )

    return {
        'created': created,
        'updated': 0,
        'skipped': skipped
    }