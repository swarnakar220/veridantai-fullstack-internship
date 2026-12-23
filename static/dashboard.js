
async function loadDashboard() {
    try {
        const response = await fetch("/api/dashboard/stats");

        if (!response.ok) {
            throw new Error("Dashboard data could not be loaded");
        }

        const data = await response.json();

        document.getElementById("total-students").textContent =
            data.total_students;

        document.getElementById("total-courses").textContent =
            data.total_courses;

        const tbody = document.getElementById("course-enrolments");
        tbody.innerHTML = "";

        if (data.enrolments_per_course.length === 0) {
            tbody.innerHTML =
                '<tr><td colspan="2">No courses available</td></tr>';
            return;
        }

        data.enrolments_per_course.forEach(item => {
            const row = document.createElement("tr");

            const nameCell = document.createElement("td");
            nameCell.textContent = item.course_name;

            const countCell = document.createElement("td");
            countCell.textContent = item.total_enrolments;

            row.appendChild(nameCell);
            row.appendChild(countCell);
            tbody.appendChild(row);
        });

    } catch (error) {
        console.error(error);
    }
}

loadDashboard();
