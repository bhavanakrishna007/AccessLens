const employeeSearch = document.getElementById("employeeSearch");
const departmentFilter = document.getElementById("departmentFilter");
const roleFilter = document.getElementById("roleFilter");
const statusFilter = document.getElementById("statusFilter");

const employeeRows = document.querySelectorAll(".employee-row");
const employeeCount = document.getElementById("employeeCount");
const noEmployees = document.getElementById("noEmployees");


function filterEmployees() {

    const search = employeeSearch.value.toLowerCase().trim();

    const department = departmentFilter.value;
    const role = roleFilter.value;
    const status = statusFilter.value;

    let count = 0;

    for (let row of employeeRows) {

        const name = row.dataset.name;
        const email = row.dataset.email;

        const matchesSearch =
            name.includes(search) || email.includes(search);

        const matchesDepartment =
            department === "All" ||
            row.dataset.department === department;

        const matchesRole =
            role === "All" ||
            row.dataset.role === role;

        const matchesStatus =
            status === "All" ||
            row.dataset.status === status;


        if (
            matchesSearch &&
            matchesDepartment &&
            matchesRole &&
            matchesStatus
        ) {

            row.hidden = false;
            count++;

        } else {

            row.hidden = true;

        }
    }

    employeeCount.textContent =
        count + " OF " + employeeRows.length + " EMPLOYEES";

    noEmployees.hidden =
        count !== 0 || employeeRows.length === 0;
}


if (employeeSearch) {

    employeeSearch.addEventListener("input", filterEmployees);

    departmentFilter.addEventListener("change", filterEmployees);

    roleFilter.addEventListener("change", filterEmployees);

    statusFilter.addEventListener("change", filterEmployees);

}


// Permission registry filters

const permissionSearch =
    document.getElementById("permissionSearch");

const permissionEmployeeFilter =
    document.getElementById("permissionEmployeeFilter");

const policyFilter =
    document.getElementById("policyFilter");

const permissionRows =
    document.querySelectorAll(".permission-row");

const permissionCount =
    document.getElementById("permissionCount");

const noPermissions =
    document.getElementById("noPermissions");


function filterPermissions() {

    const search = permissionSearch.value.toLowerCase().trim();

    const employee = permissionEmployeeFilter.value;

    const policy = policyFilter.value;

    let count = 0;

    for (let row of permissionRows) {

        const matchesSearch =
            row.dataset.name.includes(search) ||
            row.dataset.permission.includes(search);

        const matchesEmployee =
            employee === "All" ||
            row.dataset.employee === employee;

        const matchesPolicy =
            policy === "All" ||
            row.dataset.policy === policy;

        if (
            matchesSearch &&
            matchesEmployee &&
            matchesPolicy
        ) {

            row.hidden = false;
            count++;

        } else {

            row.hidden = true;

        }
    }

    permissionCount.textContent =
        count + " OF " + permissionRows.length + " ASSIGNMENTS";

    noPermissions.hidden =
        count !== 0 || permissionRows.length === 0;
}


if (permissionSearch) {

    permissionSearch.addEventListener(
        "input", filterPermissions
    );

    permissionEmployeeFilter.addEventListener(
        "change", filterPermissions
    );

    policyFilter.addEventListener(
        "change", filterPermissions
    );

}

// Security audit filters

const auditSearch = document.getElementById("auditSearch");

const auditSeverityFilter =
    document.getElementById("auditSeverityFilter");

const detectionFilter =
    document.getElementById("detectionFilter");

const auditFindings =
    document.querySelectorAll(".audit-finding");

const auditCount =
    document.getElementById("auditCount");

const noAuditFindings =
    document.getElementById("noAuditFindings");


function filterAuditFindings() {

    const search = auditSearch.value.toLowerCase().trim();

    const severity = auditSeverityFilter.value;

    const detection = detectionFilter.value;

    let count = 0;

    for (let finding of auditFindings) {

        const matchesSearch =
            finding.dataset.employee.includes(search) ||
            finding.dataset.description.includes(search) ||
            finding.dataset.type.toLowerCase().includes(search);

        const matchesSeverity =
            severity === "All" ||
            finding.dataset.severity === severity;

        const matchesDetection =
            detection === "All" ||
            finding.dataset.type === detection;

        if (
            matchesSearch &&
            matchesSeverity &&
            matchesDetection
        ) {

            finding.hidden = false;
            count++;

        } else {

            finding.hidden = true;

        }

    }

    auditCount.textContent =
        count + " OF " + auditFindings.length + " FINDINGS";

    noAuditFindings.hidden =
        count !== 0 || auditFindings.length === 0;

}


if (auditSearch) {

    auditSearch.addEventListener(
        "input", filterAuditFindings
    );

    auditSeverityFilter.addEventListener(
        "change", filterAuditFindings
    );

    detectionFilter.addEventListener(
        "change", filterAuditFindings
    );

}


// Search employee from security findings

const searchParams = new URLSearchParams(
    window.location.search
);

const investigationSearch = searchParams.get("search");


if (investigationSearch) {

    if (employeeSearch) {

        employeeSearch.value = investigationSearch;

        filterEmployees();

    }

    if (permissionSearch) {

        permissionSearch.value = investigationSearch;

        filterPermissions();

    }

}

// Activity log filters

const logSearch = document.getElementById("logSearch");

const logEmployeeFilter =
    document.getElementById("logEmployeeFilter");

const activityRows =
    document.querySelectorAll(".activity-row");

const logCount =
    document.getElementById("logCount");

const noActivityLogs =
    document.getElementById("noActivityLogs");


function filterActivityLogs() {

    const search = logSearch.value.toLowerCase().trim();

    const employee = logEmployeeFilter.value;

    let count = 0;

    for (let row of activityRows) {

        const matchesSearch =
            row.dataset.name.includes(search) ||
            row.dataset.action.includes(search);

        const matchesEmployee =
            employee === "All" ||
            row.dataset.employee === employee;

        if (matchesSearch && matchesEmployee) {

            row.hidden = false;

            count++;

        } else {

            row.hidden = true;

        }

    }

    logCount.textContent =
        count + " OF " + activityRows.length + " EVENTS";

    noActivityLogs.hidden =
        count !== 0 || activityRows.length === 0;

}


if (logSearch) {

    logSearch.addEventListener(
        "input", filterActivityLogs
    );

    logEmployeeFilter.addEventListener(
        "change", filterActivityLogs
    );

}


// ========================================
// DATA IMPORT
// ========================================

const importType = document.getElementById("id_import_type");
const csvColumns = document.getElementById("csvColumns");
const csvDescription = document.getElementById("csvDescription");

const csvFile = document.getElementById("id_csv_file");
const selectedFile = document.getElementById("selectedFile");
const uploadArea = document.querySelector(".upload-area");

const importForm = document.getElementById("dataImportForm");


const csvRequirements = {

    departments: {
        columns: "name",
        description: "Import departments before importing employees or permissions."
    },

    employees: {
        columns: "name, email, department, role, status, account_active, joined_date",
        description: "Departments must already exist. Dates must use YYYY-MM-DD."
    },

    permissions: {
        columns: "name, department, sensitivity",
        description: "Sensitivity must be Low, Medium or High."
    },

    role_policies: {
        columns: "department, role, permission",
        description: "Departments and permissions must already exist."
    },

    permission_assignments: {
        columns: "employee_email, permission, expiry_date, is_active",
        description: "Employees and permissions must already exist. Leave expiry_date empty for permanent access."
    },

    activity_logs: {
        columns: "employee_email, action, timestamp",
        description: "Use ISO timestamps, preferably with a timezone offset."
    }

};


// Update CSV instructions

function updateCsvInstructions() {

    const category = importType.value;

    const requirements = csvRequirements[category];

    if (requirements) {

        csvColumns.textContent = requirements.columns;

        csvDescription.textContent = requirements.description;

    }

}


if (importType) {

    updateCsvInstructions();

    importType.addEventListener(
        "change",
        updateCsvInstructions
    );

}


// Display selected filename

if (csvFile) {

    csvFile.addEventListener("change", function () {

        if (csvFile.files.length > 0) {

            const file = csvFile.files[0];

            selectedFile.textContent = file.name;

            uploadArea.classList.add("file-selected");

        } else {

            selectedFile.textContent = "No file selected";

            uploadArea.classList.remove("file-selected");

        }

    });

}


// Confirm import

if (importForm) {

    importForm.addEventListener("submit", function (event) {

        const confirmed = confirm(
            "This import may update existing records. Continue?"
        );

        if (!confirmed) {

            event.preventDefault();

        }

    });

}

document.querySelectorAll(".revoke-form").forEach(function(form) {

    form.addEventListener("submit", function(event) {

        const confirmed = confirm(
            "Are you sure you want to revoke this permission?"
        );

        if (!confirmed) {
            event.preventDefault();
        }

    });

});