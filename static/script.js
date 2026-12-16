async function loadProfile() {
    try {
        const response = await fetch("/api/profile");
        const data = await response.json();

        const profileDiv = document.getElementById("profile-data");
        profileDiv.innerHTML = `
            <p><strong>Name:</strong> ${data.name}</p>
            <p><strong>College:</strong> ${data.college}</p>
        `;

        const skillsDiv = document.getElementById("skills");

        data.skills.forEach(skill => {
            const skillElement = document.createElement("span");
            skillElement.className = "skill";
            skillElement.textContent = skill;
            skillsDiv.appendChild(skillElement);
        });

    } catch (error) {
        document.getElementById("profile-data").textContent =
            "Unable to load profile. Please try again.";
        console.error("Error loading profile:", error);
    }
}

loadProfile();