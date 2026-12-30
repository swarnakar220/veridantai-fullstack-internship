const csrfToken = document.querySelector('meta[name="csrf-token"]').content;
const container = document.getElementById("liveStudentsContainer");
const isAdmin = container.dataset.admin === "true";
const searchInput = document.getElementById("searchInput");
const tableBody = document.getElementById("studentsTableBody");
const loading = document.getElementById("loading");
const errorMessage = document.getElementById("errorMessage");
const emptyMessage = document.getElementById("emptyMessage");
const prevBtn = document.getElementById("prevBtn");
const nextBtn = document.getElementById("nextBtn");
const pageInfo = document.getElementById("pageInfo");
const studentForm = document.getElementById("studentForm");
const studentIdInput = document.getElementById("studentId");
const formTitle = document.getElementById("formTitle");
const saveStudentBtn = document.getElementById("saveStudentBtn");
const cancelEditBtn = document.getElementById("cancelEditBtn");
const formMessage = document.getElementById("formMessage");
let currentPage = 1;
let totalPages = 1;
let searchTerm = "";
let searchTimer;
function showFormMessage(message, isError = false) {
    if (!formMessage) return;
    formMessage.textContent = message;
    formMessage.style.color = isError ? "red" : "green";
}
function resetStudentForm() {
    if (!studentForm) return;
    studentForm.reset();
    studentIdInput.value = "";
    formTitle.textContent = "Add New Student";
    saveStudentBtn.textContent = "Add Student";
    cancelEditBtn.hidden = true;
    showFormMessage("");
}
async function loadStudents() {
    loading.hidden = false;
    errorMessage.textContent = "";
    emptyMessage.hidden = true;
    tableBody.replaceChildren();
    try {
        const params = new URLSearchParams({
            search: searchTerm,
            page: currentPage,
            per_page: 10
        });
        const response = await fetch(`/api/students?${params}`);
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || "Unable to load students.");
        }
        totalPages = data.pages || 1;
        data.items.forEach(student => {
            const row = document.createElement("tr");
            [
                student.id,
                student.name,
                student.email,
                student.college,
                student.branch,
                student.created_at
            ].forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value ?? "";
                row.appendChild(cell);
            });
            const actionCell = document.createElement("td");
            if (isAdmin) {
                const editBtn = document.createElement("button");
                editBtn.textContent = "Edit";
                editBtn.addEventListener("click", () => editStudent(student));
                const deleteBtn = document.createElement("button");
                deleteBtn.textContent = "Delete";
                deleteBtn.addEventListener("click", () => deleteStudent(student.id));
                actionCell.append(editBtn, deleteBtn);
            } else {
                actionCell.textContent = "Admin access required";
            }
            row.appendChild(actionCell);
            tableBody.appendChild(row);
        });
        emptyMessage.hidden = data.items.length !== 0;
        pageInfo.textContent = `Page ${data.page} of ${data.pages}`;
        prevBtn.disabled = data.page <= 1;
        nextBtn.disabled = data.page >= data.pages;
    } catch (error) {
        errorMessage.textContent = error.message;
    } finally {
        loading.hidden = true;
    }
}
// EDIT: Load existing details into the same form
function editStudent(student) {
    if (!studentForm) return;
    studentIdInput.value = student.id;
    document.getElementById("studentName").value = student.name;
    document.getElementById("studentEmail").value = student.email;
    document.getElementById("studentCollege").value = student.college;
    document.getElementById("studentBranch").value = student.branch;
    formTitle.textContent = "Edit Student";
    saveStudentBtn.textContent = "Save Changes";
    cancelEditBtn.hidden = false;
    showFormMessage("Editing student #" + student.id);
    studentForm.scrollIntoView({
        behavior: "smooth",
        block: "center"
    });
}
// ADD / UPDATE using the same form
if (studentForm) {
    studentForm.addEventListener("submit", async event => {
        event.preventDefault();
        const id = studentIdInput.value;
        const student = {
            name: document.getElementById("studentName").value.trim(),
            email: document.getElementById("studentEmail").value.trim(),
            college: document.getElementById("studentCollege").value.trim(),
            branch: document.getElementById("studentBranch").value.trim()
        };
        const url = id
            ? `/api/students/${id}`
            : "/api/students";
        const method = id ? "PUT" : "POST";
        saveStudentBtn.disabled = true;
        showFormMessage("Saving student...");
        try {
            const response = await fetch(url, {
                method,
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken
                },
                body: JSON.stringify(student)
            });
            const data = await response.json();
            if (!response.ok) {
                throw new Error(
                    data.error || data.message || "Unable to save student."
                );
            }
            showFormMessage(
                id
                    ? "Student updated successfully!"
                    : "Student added successfully!"
            );
            resetStudentForm();
            currentPage = 1;
            await loadStudents();
        } catch (error) {
            showFormMessage(error.message, true);
        } finally {
            saveStudentBtn.disabled = false;
        }
    });
    cancelEditBtn.addEventListener("click", resetStudentForm);
}
// DELETE
async function deleteStudent(studentId) {
    if (!confirm("Are you sure you want to delete this student?")) return;
    try {
        const response = await fetch(`/api/students/${studentId}`, {
            method: "DELETE",
            headers: { "X-CSRFToken": csrfToken }
        });
        let data = {};
        if (response.status !== 204) {
            data = await response.json();
        }
        if (!response.ok) {
            throw new Error(
                data.error || data.message || "Unable to delete student."
            );
        }
        alert("Student deleted successfully!");
        await loadStudents();
    } catch (error) {
        errorMessage.textContent = error.message;
    }
}
// SEARCH
searchInput.addEventListener("input", () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => {
        searchTerm = searchInput.value.trim();
        currentPage = 1;
        loadStudents();
    }, 400);
});
// PAGINATION
prevBtn.addEventListener("click", () => {
    if (currentPage > 1) {
        currentPage--;
        loadStudents();
    }
});
nextBtn.addEventListener("click", () => {
    if (currentPage < totalPages) {
        currentPage++;
        loadStudents();
    }
});
loadStudents();

