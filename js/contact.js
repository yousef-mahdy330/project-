
// Get the contact form and its elements
const contactForm = document.getElementById("contactForm");
const formMessage = document.getElementById("formMessage");
const submitButton = contactForm.querySelector("button[type='submit']");
const fields = contactForm.querySelectorAll("input, textarea, select");

const subjectSelect = document.getElementById("subject");
const otherSubjectGroup = document.getElementById("otherSubjectGroup");
const otherSubject = document.getElementById("otherSubject");

// Check if all required fields have been filled in
function updateButton() {
    const allFilled = Array.from(fields).every(field =>
        field.disabled || field.value.trim() !== ""
    );

    // Disable the button if at least one required field is empty
    submitButton.disabled = !allFilled;
}

// Show the extra input when Other is selected
subjectSelect.addEventListener("change", function() {

    if (subjectSelect.value === "Other") {
        otherSubjectGroup.hidden = false;
        otherSubject.disabled = false;
        otherSubject.required = true;
    } else {
        otherSubjectGroup.hidden = true;
        otherSubject.disabled = true;
        otherSubject.required = false;
        otherSubject.value = "";
    }

    updateButton();
});

// Check the fields whenever the user types something
fields.forEach(field => field.addEventListener("input", updateButton));

// Disable the submit button initially
updateButton();

// Handle the form submission
contactForm.addEventListener("submit", function(event) {

    // Prevent the page from refreshing when the form is submitted
    event.preventDefault();

    // Get the values entered by the user and remove extra spaces
    const name = document.getElementById("name").value.trim();
    const email = document.getElementById("email").value.trim();
    const subject = subjectSelect.value === "Other"
        ? otherSubject.value.trim()
        : subjectSelect.value;
    const message = document.getElementById("message").value.trim();

    // Make sure all required fields have been filled in
    if (!name || !email || !subject || !message) {
        formMessage.style.color = "red";
        formMessage.textContent = "Please fill in all fields.";
        return;
    }

    // Display a success message
    formMessage.style.color = "green";
    formMessage.textContent = "Thank you! Your message has been received.";

    // Clear the form and disable the button again
    contactForm.reset();
    otherSubjectGroup.hidden = true;
    otherSubject.disabled = true;
    updateButton();
});
