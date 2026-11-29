<!DOCTYPE html>

<html>

<head>

    <title>Contact Us</title>

    <link rel="stylesheet" href="css/contact.css">

</head>

<body>

    <h1>Contact Us</h1>

    <p>We would love to hear from you!</p>

    <h3>Our Information</h3>

    <p>Email: info@example.com</p>

    <p>Phone: +20 100 000 0000</p>

    <p>Location: Egypt</p>

    <h3>Send Us a Message</h3>

    <form id="contactForm">

        <label>Name:</label>

        <input type="text" id="name" required>

        <br><br>

        <label>Email:</label>

        <input type="email" id="email" required>

        <br><br>

        <label>Subject:</label>

        <input type="text" id="subject" required>

        <br><br>

        <label>Message:</label>

        <textarea id="message" required></textarea>

        <br><br>

        <button type="submit">Send Message</button>

    </form>

    <p id="result"></p>

    <script src="js/contact.js"></script>

</body>

</html>
