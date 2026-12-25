// Talks to the Django cart and keeps the navbar badge up to date.

function csrfToken() {
    const match = document.cookie.match(/(?:^|; )csrftoken=([^;]+)/);
    return match ? match[1] : "";
}

async function cartRequest(body) {
    const response = await fetch("/api/cart/", body ? {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken() },
        body: JSON.stringify(body)
    } : undefined);
    if (!response.ok) throw new Error("Cart request failed");
    const cart = await response.json();
    updateBadge(cart.count);
    return cart;
}

function updateBadge(count) {
    const link = document.querySelector('.nav-links a[href="cart.html"]');
    if (!link) return;
    let badge = link.querySelector(".cart-badge");
    if (!badge) {
        badge = document.createElement("span");
        badge.className = "cart-badge";
        link.appendChild(badge);
    }
    badge.textContent = count;
    badge.hidden = count === 0;
}

// Used by the "Add to cart" buttons
async function addToCart(id, button) {
    button.disabled = true;
    try {
        const before = await cartRequest();
        const held = cart => cart.items.find(item => item.id === id)?.quantity || 0;
        const after = await cartRequest({ action: "add", id });
        button.textContent = held(after) > held(before) ? "Added ✓" : "No more in stock";
        button.classList.add("added");
    } catch {
        button.textContent = "Couldn't add, try again";
    }
    setTimeout(() => {
        button.textContent = "Add to cart";
        button.classList.remove("added");
        button.disabled = false;
    }, 1500);
}

cartRequest().catch(() => {});
