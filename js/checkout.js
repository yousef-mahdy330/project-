const checkoutContent = document.getElementById("checkout-content");
const checkoutMoney = value => `${Number(value).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })} EGP`;
const checkoutEscape = value => String(value).replace(/[&<>"']/g, char => `&#${char.charCodeAt(0)};`);
let currentCart;

function checkoutCsrfToken() {
    const match = document.cookie.match(/(?:^|; )csrftoken=([^;]+)/);
    return match ? decodeURIComponent(match[1]) : "";
}

function shippingFor(subtotal) {
    return subtotal >= 1000 ? 0 : 50;
}

function drawCheckout(cart) {
    currentCart = cart;
    if (!cart.items.length) {
        checkoutContent.innerHTML = `
            <div class="empty-cart">
                <h2>Your cart is empty</h2>
                <p>Add items before placing an order.</p>
                <a class="button primary" href="products.html">Browse products</a>
            </div>`;
        return;
    }

    const shipping = shippingFor(cart.subtotal);
    const rows = cart.items.map(item => `
        <li class="checkout-item">
            <span>${checkoutEscape(item.name)} <span class="checkout-quantity">× ${item.quantity}</span></span>
            <strong>${checkoutMoney(item.line_total)}</strong>
        </li>`).join("");

    checkoutContent.innerHTML = `
        <div class="checkout-layout">
            <form class="checkout-form" id="checkout-form">
                <h2>Delivery details</h2>
                <label for="checkout-name">Full name</label>
                <input id="checkout-name" name="name" autocomplete="name" maxlength="200" required>
                <label for="checkout-email">Email address</label>
                <input id="checkout-email" name="email" type="email" autocomplete="email" maxlength="254" required>
                <label for="checkout-phone">Phone number</label>
                <input id="checkout-phone" name="phone" type="tel" autocomplete="tel" maxlength="30" required>
                <label for="checkout-address">Delivery address</label>
                <textarea id="checkout-address" name="address" autocomplete="street-address" rows="4" required></textarea>
                <fieldset class="payment-choice">
                    <legend>Payment</legend>
                    <label><input type="radio" checked disabled> Cash on delivery</label>
                    <p>Pay in cash when your order arrives.</p>
                </fieldset>
                <p class="checkout-error" id="checkout-error" role="alert" hidden></p>
                <button class="button primary" type="submit">Place order</button>
                <a class="back-to-cart" href="cart.html">Back to cart</a>
            </form>
            <aside class="cart-summary checkout-summary">
                <h2>Order summary</h2>
                <ul class="checkout-items">${rows}</ul>
                <div class="summary-row"><span>Subtotal</span><span>${checkoutMoney(cart.subtotal)}</span></div>
                <div class="summary-row"><span>Delivery</span><span>${shipping ? checkoutMoney(shipping) : "Free"}</span></div>
                <div class="summary-row total"><span>Total</span><span>${checkoutMoney(cart.subtotal + shipping)}</span></div>
                <p class="checkout-note">Free delivery on orders of 1,000 EGP or more.</p>
            </aside>
        </div>`;

    document.getElementById("checkout-form").addEventListener("submit", submitCheckout);
}

async function submitCheckout(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const button = form.querySelector('[type="submit"]');
    const error = document.getElementById("checkout-error");
    if (!form.reportValidity()) return;
    button.disabled = true;
    button.textContent = "Placing order…";
    error.hidden = true;

    const payload = Object.fromEntries(new FormData(form));
    try {
        const response = await fetch("/api/checkout/", {
            method: "POST",
            headers: { "Content-Type": "application/json", "X-CSRFToken": checkoutCsrfToken() },
            body: JSON.stringify(payload)
        });
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || "We couldn't place your order. Please try again.");
        updateBadge(0);
        showConfirmation(result);
    } catch (err) {
        error.textContent = err.message || "We couldn't place your order. Please try again.";
        error.hidden = false;
        button.disabled = false;
        button.textContent = "Place order";
    }
}

function showConfirmation(order) {
    document.getElementById("checkout-title").textContent = "Order confirmed";
    document.getElementById("banner-text").textContent = `Thank you. Your order #${order.order_id} has been placed.`;
    document.querySelectorAll(".steps .step").forEach((step, index) => {
        step.classList.toggle("active", index === 2);
        step.classList.toggle("done", index < 2);
    });
    checkoutContent.innerHTML = `
        <section class="order-confirmation" aria-live="polite">
            <div class="confirmation-check" aria-hidden="true">✓</div>
            <h2>Thanks for your order!</h2>
            <p>Your order <strong>#${order.order_id}</strong> is saved. Pay ${checkoutMoney(order.total)} in cash when it arrives.</p>
            <div class="confirmation-total"><span>Order total</span><strong>${checkoutMoney(order.total)}</strong></div>
            <a class="button primary" href="products.html">Continue shopping</a>
        </section>`;
}

cartRequest().then(drawCheckout).catch(() => {
    checkoutContent.innerHTML = '<p class="checkout-error">We couldn’t load your cart. Refresh the page to try again.</p>';
});
