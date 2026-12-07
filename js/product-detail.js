// One page for every product: the id in the link (product.html?id=5) picks which one to show.

const detail = document.getElementById("product-detail");

const id = Number(new URLSearchParams(window.location.search).get("id"));
const product = products.find(item => item.id === id);

if (product) {
    showProduct(product);
} else {
    document.title = "Product not found - NileCart";
    detail.innerHTML = `
        <p class="not-found">Sorry, we couldn't find that product.
        <a href="products.html">Browse all products</a></p>
    `;
}

function showProduct(product) {
    document.title = `${product.name} - NileCart`;

    // Stock message: out of stock, running low, or in stock
    let stockClass = "in-stock";
    let stockText = "In stock";
    if (product.stock === 0) {
        stockClass = "out-of-stock";
        stockText = "Out of stock";
    } else if (product.stock <= 5) {
        stockClass = "low-stock";
        stockText = `Only ${product.stock} left`;
    }

    // Rating shown as stars, for example 4.5 becomes ★★★★☆ 4.5
    const filledStars = Math.round(product.rating);
    const stars = "★".repeat(filledStars) + "☆".repeat(5 - filledStars);

    const specsList = product.specs.map(spec => `<li>${spec}</li>`).join("");
    const outOfStock = product.stock === 0;

    detail.innerHTML = `
        <div class="detail-layout">
            <div class="detail-image">
                <img src="${product.image}" alt="${product.name}">
            </div>

            <div class="detail-info">
                <p class="detail-category">${product.category}</p>
                <h1>${product.name}</h1>
                <p class="detail-rating">${stars} ${product.rating}</p>
                <p class="detail-price">${product.price.toLocaleString("en-US")} EGP</p>
                <p class="detail-stock ${stockClass}">${stockText}</p>

                <p class="detail-description">${product.description}</p>

                <h2>Specifications</h2>
                <ul class="detail-specs">${specsList}</ul>

                <button class="add-button" ${outOfStock ? "disabled" : ""}>
                    ${outOfStock ? "Out of stock" : "Add to cart"}
                </button>
            </div>
        </div>
    `;

    // Missing photo: show the placeholder instead of a broken image
    detail.querySelector("img").addEventListener("error", event => {
        event.target.src = PLACEHOLDER;
    }, { once: true });

    // Add to cart feedback (there's no cart page yet, so it only confirms the click)
    const addButton = detail.querySelector(".add-button");
    addButton.addEventListener("click", () => {
        addButton.textContent = "Added ✓";
        addButton.classList.add("added");

        setTimeout(() => {
            addButton.textContent = "Add to cart";
            addButton.classList.remove("added");
        }, 1500);
    });
}