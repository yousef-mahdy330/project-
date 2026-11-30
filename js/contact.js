const contactForm = document.getElementById("contactForm");
const formMessage = document.getElementById("formMessage");
const submitButton = contactForm.querySelector("button[type='submit']");
const fields = contactForm.querySelectorAll("input, textarea");

// Enable the button only when every field has text in it
function updateButton() {
    const allFilled = Array.from(fields).every(field => field.value.trim() !== "");
    submitButton.disabled = !allFilled;
}

// Re-check every time the user types
fields.forEach(field => field.addEventListener("input", updateButton));

// Start with the button disabled
updateButton();

contactForm.addEventListener("submit", function(event) {

    event.preventDefault();

    const name = document.getElementById("name").value.trim();
    const email = document.getElementById("email").value.trim();
    const subject = document.getElementById("subject").value.trim();
    const message = document.getElementById("message").value.trim();

    if (!name || !email || !subject || !message) {
        formMessage.style.color = "red";
        formMessage.textContent = "Please fill in all fields.";
        return;
    }

    formMessage.style.color = "green";
    formMessage.textContent =
        "Thank you! Your message has been received.";

    contactForm.reset();
    updateButton();
});