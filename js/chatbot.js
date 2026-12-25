// Shopping assistant: a guided chat with fixed buttons and ready-made answers.
// Needs data.js (the product list) to be loaded first.
//
// The whole conversation lives in the "flow" object below. To change an answer, edit its message.
// Each step ("node") has a message and a list of buttons. A button can:
//   next    - go to another step
//   href    - open a page
//   onPick  - remember a choice first (used by the Find a product steps)

const PRODUCT_PAGE = "product.html";     // the page that shows a single product
const PRODUCTS_PAGE = "products.html";
const CONTACT_PAGE = "contact.html";

// ---------- Product data (from data.js) ----------
const catalog = typeof products !== "undefined" ? products : [];
const categories = [];   // filled once the products have loaded

// What the customer picked in the Find a product steps
const choice = { category: null, budget: null };

const BUDGETS = [
    { label: "Under 1,000 EGP",    test: price => price < 1000 },
    { label: "1,000 to 5,000 EGP", test: price => price >= 1000 && price <= 5000 },
    { label: "Over 5,000 EGP",     test: price => price > 5000 },
    { label: "Any budget",         test: () => true }
];

// ---------- The conversation (EDIT THE ANSWERS HERE) ----------
const backToMenu = { label: "Back to menu", next: "menu" };

const mainOptions = [
    { label: "Find a product",        next: "category" },
    { label: "Shipping and delivery", next: "shipping" },
    { label: "Returns and refunds",   next: "returns" },
    { label: "Payment methods",       next: "payment" },
    { label: "Warranty",              next: "warranty" },
    { label: "Track my order",        next: "tracking" },
    { label: "Contact us",            next: "contact" }
];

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
    },

    // ----- Find a product: category, then budget, then the top picks -----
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
        // In stock, in the chosen category and budget, best rated first, top 3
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
};

// ---------- Build the widget ----------
const widget = document.createElement("div");
widget.className = "chat-widget";
widget.innerHTML = `
    <button class="chat-toggle" aria-label="Open shopping assistant">
        <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M21 15a2 2 0 0 1-2 2H8l-5 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
        </svg>
    </button>
    <div class="chat-panel" hidden>
        <div class="chat-header">
            <span>Shopping assistant</span>
            <button class="chat-close" aria-label="Close">&times;</button>
        </div>
        <div class="chat-messages"></div>
        <div class="chat-options"></div>
        <!-- A text box for talking to staff can be added here later -->
    </div>
`;
document.body.appendChild(widget);

const toggleButton = widget.querySelector(".chat-toggle");
const panel = widget.querySelector(".chat-panel");
const closeButton = widget.querySelector(".chat-close");
const messages = widget.querySelector(".chat-messages");
const optionsArea = widget.querySelector(".chat-options");

let busy = false;   // true while the bot is "typing", so buttons can't be double-clicked

toggleButton.addEventListener("click", () => {
    panel.hidden = !panel.hidden;
});

closeButton.addEventListener("click", () => {
    panel.hidden = true;
});

// ---------- Showing things in the chat ----------
const wait = ms => new Promise(resolve => setTimeout(resolve, ms));

function addMessage(text, sender) {
    const bubble = document.createElement("div");
    bubble.className = `chat-bubble ${sender}`;
    bubble.textContent = text;
    messages.appendChild(bubble);
    messages.scrollTop = messages.scrollHeight;
    return bubble;
}

function addProductCards(ids) {
    const list = document.createElement("div");
    list.className = "chat-products";

    ids.forEach(id => {
        const product = catalog.find(item => item.id === id);
        if (!product) return;

        const card = document.createElement("a");
        card.className = "chat-product";
        card.href = `${PRODUCT_PAGE}?id=${product.id}`;

        const image = document.createElement("img");
        image.src = product.image;
        image.alt = product.name;
        // If the project has a placeholder image (data.js), use it for missing photos
        image.addEventListener("error", () => {
            if (typeof PLACEHOLDER !== "undefined") image.src = PLACEHOLDER;
        }, { once: true });

        const info = document.createElement("span");
        info.className = "chat-product-info";

        const name = document.createElement("strong");
        name.textContent = product.name;

        const price = document.createElement("span");
        price.textContent = `${product.price.toLocaleString("en-US")} EGP`;

        info.append(name, price);
        card.append(image, info);
        list.appendChild(card);
    });

    messages.appendChild(list);
    messages.scrollTop = messages.scrollHeight;
}

function setOptions(options) {
    optionsArea.innerHTML = "";

    options.forEach(option => {
        if (option.href) {
            // A link to another page
            const link = document.createElement("a");
            link.className = "chat-option link";
            link.href = option.href;
            link.textContent = option.label;
            optionsArea.appendChild(link);
        } else {
            const button = document.createElement("button");
            button.type = "button";
            button.className = "chat-option";
            button.textContent = option.label;
            button.addEventListener("click", () => pickOption(option));
            optionsArea.appendChild(button);
        }
    });
}

// ---------- Moving through the conversation ----------
async function showNode(id) {
    busy = true;
    setOptions([]);   // hide the buttons while the bot types

    const typing = addMessage("Typing...", "bot typing");
    await wait(350);
    typing.remove();

    // A step is either a ready object or a function that builds one (for the product steps)
    const node = typeof flow[id] === "function" ? flow[id]() : flow[id];

    addMessage(node.message, "bot");
    if (node.productIds) addProductCards(node.productIds);
    setOptions(node.options);

    busy = false;
}

function pickOption(option) {
    if (busy) return;

    addMessage(option.label, "user");
    if (option.onPick) option.onPick();
    showNode(option.next);
}

// ---------- Start ----------
productsReady
    .then(() => categories.push(...new Set(catalog.map(product => product.category))))
    .catch(() => {})
    .finally(() => showNode("start"));