// Draws the cart from the Django session cart.

const content = document.getElementById("cart-content");
const FREE_SHIPPING = 1000;   // free delivery on orders over this amount
const money = value => `${value.toLocaleString("en-US")} EGP`;
const escapeHtml = text => String(text).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);

function draw(cart) {
    document.getElementById("banner-text").textContent =
        cart.count === 1 ? "1 item" : `${cart.count} items`;

    if (!cart.items.length) {
        content.innerHTML = `
            <div class="empty-cart">
                <h2>Your cart is empty</h2>
                <p>Add a product and it will show up here.</p>
                <a class="button primary" href="products.html">Browse products</a>
            </div>`;
        return;
    }

    const rows = cart.items.map(item => `
        <div class="cart-item">
            <img src="${escapeHtml(item.image)}" alt="${escapeHtml(item.name)}">
            <div class="cart-item-info">
                <p class="cart-item-category">${escapeHtml(item.category)}</p>
                <h3><a href="product.html?id=${item.id}">${escapeHtml(item.name)}</a></h3>
                <p class="cart-item-price">${money(item.price)}</p>
            </div>
            <div class="quantity">
                <button class="qty-button" data-id="${item.id}" data-quantity="${item.quantity - 1}" aria-label="Decrease quantity">−</button>
                <span class="qty-value">${item.quantity}</span>
                <button class="qty-button" data-id="${item.id}" data-quantity="${item.quantity + 1}" aria-label="Increase quantity" ${item.quantity >= item.stock ? "disabled" : ""}>+</button>
            </div>
            <p class="cart-item-total">${money(item.line_total)}</p>
            <button class="remove-button" data-id="${item.id}" data-quantity="0" aria-label="Remove">&times;</button>
        </div>`).join("");

    const free = cart.subtotal >= FREE_SHIPPING;
    content.innerHTML = `
        <div class="cart-layout">
            <div class="cart-items">${rows}</div>
            <aside class="cart-summary">
                <h2>Order summary</h2>
                <div class="summary-row total"><span>Subtotal</span><span>${money(cart.subtotal)}</span></div>
                <div class="shipping-progress">
                    <p>${free ? "You get free delivery" : `Delivery is free on orders of ${money(FREE_SHIPPING)} or more`}</p>
                    <div class="progress-track"><div class="progress-bar ${free ? "full" : ""}" style="width: ${Math.min(100, cart.subtotal / FREE_SHIPPING * 100)}%"></div></div>
                </div>
                <a class="button primary" href="checkout.html">Continue to checkout</a>
                <button class="clear-button" data-clear>Clear cart</button>
            </aside>
        </div>`;

    content.querySelectorAll("img").forEach(img =>
        img.addEventListener("error", () => { img.src = "images/placeholder.svg"; }, { once: true }));
}

function showError() {
    content.innerHTML = `<p>We couldn't load your cart. Refresh the page to try again.</p>`;
}

content.addEventListener("click", event => {
    const button = event.target.closest("button");
    if (!button) return;
    button.disabled = true;
    const body = "clear" in button.dataset
        ? { action: "clear" }
        : { action: "set", id: Number(button.dataset.id), quantity: Number(button.dataset.quantity) };
    cartRequest(body).then(draw).catch(showError);
});

cartRequest().then(draw).catch(showError);
