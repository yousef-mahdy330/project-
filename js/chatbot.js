const PRODUCT_PAGE = "product.html";
const PRODUCTS_PAGE = "products.html";
const CONTACT_PAGE = "contact.html";

// Product data
const catalog = typeof products !== "undefined" ? products : [];
const categories = [...new Set(catalog.map(product => product.category))];

// Customer choices
const choice = { category: null, budget: null };

// Budget options
const BUDGETS = [
    { label: "Under 1,000 EGP", test: price => price < 1000 },
    { label: "1,000 to 5,000 EGP", test: price => price >= 1000 && price <= 5000 },
    { label: "Over 5,000 EGP", test: price => price > 5000 },
    { label: "Any budget", test: () => true }
];