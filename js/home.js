// Fade the "Why shop with us" items in as they scroll into view

// Marks the page as JS-enabled, so the items are only hidden when this script is running
document.documentElement.classList.add('js');

const features = document.querySelectorAll('.feature');

const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.classList.add('visible');
            observer.unobserve(entry.target);   // animate once, then stop watching
        }
    });
}, { threshold: 0.2 });

features.forEach(feature => observer.observe(feature));