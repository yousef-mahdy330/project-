// The product list (and PLACEHOLDER) come from data.js, which must load first

const grid = document.getElementById("product-grid");
const searchInput = document.getElementById("search");
const sortSelect = document.getElementById("sort");
const categoryButtons = document.getElementById("category-buttons");
const resultCount = document.getElementById("result-count");
const noResults = document.getElementById("no-results");

let selectedCategory = "All";

// ---------- Category buttons ----------
function createCategoryButtons() {
    // "All" plus each category that appears in the product list
    const categories = ["All", ...new Set(products.map(product => product.category))];

    categories.forEach(category => {
        const button = document.createElement("button");
        button.className = "category-button";
        button.textContent = category;
        if (category === selectedCategory) {
            button.classList.add("active");
        }

        button.addEventListener("click", () => {
            selectedCategory = category;
            document.querySelectorAll(".category-button").forEach(b => b.classList.remove("active"));
            button.classList.add("active");
            showProducts();
        });

        categoryButtons.appendChild(button);
    });
}

// ---------- Product cards ----------
function createCard(product) {
    const link = `product.html?id=${product.id}`;
    const outOfStock = product.stock === 0;

    return `
        <div class="product-card">
            <a href="${link}">
                <img src="${product.image}" alt="${product.name}">
            </a>
            <div class="product-info">
                <p class="product-category">${product.category}</p>
                <h3 class="product-name"><a href="${link}">${product.name}</a></h3>
                <p class="product-price">${product.price.toLocaleString("en-US")} EGP</p>
                <button class="add-button" ${outOfStock ? "disabled" : ""}>
                    ${outOfStock ? "Out of stock" : "Add to cart"}
                </button>
            </div>
        </div>
    `;
}

// Filter by category and search text, then sort, then draw the cards
function showProducts() {
    const searchText = searchInput.value.trim().toLowerCase();

    let list = products.filter(product => {
        const matchesCategory = selectedCategory === "All" || product.category === selectedCategory;
        const matchesSearch = product.name.toLowerCase().includes(searchText);
        return matchesCategory && matchesSearch;
    });

    const sortBy = sortSelect.value;
    if (sortBy === "price-asc") {
        list.sort((a, b) => a.price - b.price);
    } else if (sortBy === "price-desc") {
        list.sort((a, b) => b.price - a.price);
    } else if (sortBy === "name") {
        list.sort((a, b) => a.name.localeCompare(b.name));
    }

    grid.innerHTML = list.map(createCard).join("");
    resultCount.textContent = `Showing ${list.length} of ${products.length} products`;
    noResults.hidden = list.length > 0;

    // If a product photo is missing, show the placeholder instead of a broken image
    grid.querySelectorAll("img").forEach(img => {
        img.addEventListener("error", () => {
            img.src = PLACEHOLDER;
        }, { once: true });
    });
}

// ---------- Add to cart feedback ----------
// (There's no cart page yet, so the button only confirms the click.)
grid.addEventListener("click", event => {
    const button = event.target.closest(".add-button");
    if (!button) return;

    button.textContent = "Added ✓";
    button.classList.add("added");

    setTimeout(() => {
        button.textContent = "Add to cart";
        button.classList.remove("added");
    }, 1500);
});

// ---------- Start ----------
searchInput.addEventListener("input", showProducts);
sortSelect.addEventListener("change", showProducts);

createCategoryButtons();
showProducts();