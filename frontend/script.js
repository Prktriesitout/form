
const form = document.getElementById("userForm");
const submitBtn = document.getElementById("submitBtn");
const dialogueBox = document.getElementById("dialogueBox");
const jokeText = document.getElementById("jokeText");
const jokeSource = document.getElementById("jokeSource");
const statusMessage = document.getElementById("statusMessage");

function formatApiError(detail) {
    if (Array.isArray(detail)) {
        return detail.map((item) => {
            const location = Array.isArray(item.loc)
                ? item.loc.filter((part) => part !== "body").join(".")
                : "request";
            return `${location || "request"}: ${item.msg || "Invalid value"}`;
        }).join("; ");
    }

    return typeof detail === "string" ? detail : null;
}

form.addEventListener("submit", async function (event) {
    event.preventDefault();

    if (submitBtn.disabled) {
        return;
    }

    submitBtn.disabled = true;
    submitBtn.textContent = "Generating your joke...";
    dialogueBox.classList.add("hidden");
    statusMessage.textContent = "Please wait...";

    const userData = {
        name: document.getElementById("name").value,
        email: document.getElementById("email").value,
        phone: document.getElementById("phone").value,
        designation: document.getElementById("designation").value
    };

    try {
        const response = await fetch(
            "http://127.0.0.1:8001/api/submit",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(userData)
            }
        );

        let result;
        try {
            result = await response.json();
        } catch {
            throw new Error(
                `The server returned an unreadable response (HTTP ${response.status}).`
            );
        }

        if (!response.ok) {
            throw new Error(
                formatApiError(result.detail) ||
                `Submission failed (HTTP ${response.status}).`
            );
        }

        if (
            !result ||
            typeof result.joke !== "string" ||
            typeof result.source !== "string"
        ) {
            throw new Error("The server response did not include a joke and source.");
        }

        jokeText.textContent = result.joke;
        jokeSource.textContent =
            "Source: " + result.source.toUpperCase();

        dialogueBox.classList.remove("hidden");
        statusMessage.textContent = "Submission successful!";

    } catch (error) {
        statusMessage.textContent =
            error instanceof TypeError && error.message === "Failed to fetch"
                ? "Could not reach the backend. Check that FastAPI is running and that the frontend URL is allowed by CORS."
                : error instanceof Error
                    ? error.message
                    : "An unexpected error occurred.";
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = "Submit Details";
    }
});
