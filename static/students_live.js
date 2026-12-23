const searchInput = document.getElementById("searchInput");
const tableBody = document.getElementById("studentsTableBody");
const isAuthenticated =
    document.getElementById("liveStudentsContainer").dataset.authenticated === "true";
const loading = document.getElementById("loading");
const errorMessage = document.getElementById("errorMessage");
const emptyMessage = document.getElementById("emptyMessage");

const prevBtn = document.getElementById("prevBtn");
const nextBtn = document.getElementById("nextBtn");
const pageInfo = document.getElementById("pageInfo");

let currentPage = 1;
let totalPages = 1;
let searchTerm = "";
let searchTimer;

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

        if (!response.ok) {
            throw new Error("Unable to load students.");
        }

        const data = await response.json();

        totalPages = data.pages;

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

if (isAuthenticated) {
    const editBtn = document.createElement("button");
    editBtn.textContent = "Edit";

    editBtn.addEventListener("click", () => {
        editStudent(student);
    });

    const deleteBtn = document.createElement("button");
    deleteBtn.textContent = "Delete";

    deleteBtn.addEventListener("click", () => {
        deleteStudent(student.id);
    });

    actionCell.appendChild(editBtn);
    actionCell.appendChild(deleteBtn);
} else {
    actionCell.textContent = "Login required";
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
async function editStudent(student) {
    const name = prompt("Enter student name:", student.name);
    if (name === null) return;

    const email = prompt("Enter student email:", student.email);
    if (email === null) return;

    const college = prompt("Enter college name:", student.college);
    if (college === null) return;

    const branch = prompt("Enter branch:", student.branch);
    if (branch === null) return;

    try {
        const response = await fetch(`/api/students/${student.id}`, {
            method: "PUT",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                name,
                email,
                college,
                branch
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to update student.");
        }

        alert("Student updated successfully!");
        loadStudents();

    } catch (error) {
        alert(error.message);
    }
}
async function deleteStudent(studentId) {
    const confirmed = confirm(
        "Are you sure you want to delete this student?"
    );

    if (!confirmed) return;

    try {
        const response = await fetch(`/api/students/${studentId}`, {
            method: "DELETE"
        });

        if (!response.ok) {
            const data = await response.json();
            throw new Error(data.error || "Unable to delete student.");
        }

        alert("Student deleted successfully!");
        loadStudents();

    } catch (error) {
        alert(error.message);
    }
}
searchInput.addEventListener("input", () => {
    clearTimeout(searchTimer);

    searchTimer = setTimeout(() => {
        searchTerm = searchInput.value.trim();
        currentPage = 1;
        loadStudents();
    }, 400);
});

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