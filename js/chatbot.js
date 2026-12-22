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
const backToMenu = { label: "Back to menu", next: "menu" };

const mainOptions = [
    { label: "Find a product", next: "category" },
    { label: "Shipping and delivery", next: "shipping" },
    { label: "Returns and refunds", next: "returns" },
    { label: "Payment methods", next: "payment" },
    { label: "Warranty", next: "warranty" },
    { label: "Track my order", next: "tracking" },
    { label: "Contact us", next: "contact" }
].filter(option => option.next !== "category" || catalog.length > 0);

const flow = {
    start: {
        message: "Hi! I'm the NileCart assistant. What can I help you with?",
        options: mainOptions
    },

    menu: {
        message: "Is there anything else I can help you with?",
        options: mainOptions
    },

    shipping: {
        message: "We deliver across Egypt. Orders usually arrive within 2 to 4 working days, and delivery is free on orders over 1,000 EGP.",
        options: [backToMenu]
    },

    returns: {
        message: "You can return most items within 14 days of delivery, as long as they're unused and in their original packaging. Contact us with your order number and we'll arrange the pickup and your refund.",
        options: [backToMenu]
    },

    payment: {
        message: "You can pay by credit or debit card, or with cash on delivery.",
        options: [backToMenu]
    },

    warranty: {
        message: "Our electronics come with a 1-year warranty. Keep your invoice, because you'll need it to make a claim.",
        options: [backToMenu]
    },

    tracking: {
        message: "Order tracking isn't available yet. If you need an update on an order, contact us and have your order number ready.",
        options: [
            { label: "Contact us", next: "contact" },
            backToMenu
        ]
    },

    contact: {
        message: "You can reach us at info@example.com or +20 100 000 0000. We're happy to help.",
        options: [
            { label: "Open the contact page", href: CONTACT_PAGE },
            backToMenu
        ]
    }
};
// Find a product: category, budget, then recommendations
category: () => ({
    message: "What kind of product are you looking for?",
    options: [
        ...categories.map(category => ({
            label: category,
            next: "budget",
            onPick: () => { choice.category = category; }
        })),
        backToMenu
    ]
}),

budget: () => ({
    message: `Great. What's your budget for ${choice.category}?`,
    options: [
        ...BUDGETS.map(budget => ({
            label: budget.label,
            next: "results",
            onPick: () => { choice.budget = budget; }
        })),
        { label: "Choose another category", next: "category" }
    ]
}),

results: () => {
    const matches = catalog
        .filter(product => product.stock > 0)
        .filter(product => product.category === choice.category)
        .filter(product => choice.budget.test(product.price))
        .sort((a, b) => b.rating - a.rating)
        .slice(0, 3);

    if (matches.length === 0) {
        return {
            message: `I couldn't find any ${choice.category} in that budget. Want to try something else?`,
            options: [
                { label: "Change budget", next: "budget" },
                { label: "Change category", next: "category" },
                backToMenu
            ]
        };
    }

    return {
        message: `Top picks in ${choice.category} (${choice.budget.label}):`,
        productIds: matches.map(product => product.id),
        options: [
            { label: "Change budget", next: "budget" },
            { label: "Other categories", next: "category" },
            { label: "Browse all products", href: PRODUCTS_PAGE },
            backToMenu
        ]
    };
}