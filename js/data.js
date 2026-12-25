// Products come from the Django database (GET /api/products/).
// Scripts that need them wait for productsReady.

const PLACEHOLDER = "images/placeholder.svg";
const products = [];

const productsReady = fetch("/api/products/")
    .then(response => {
        if (!response.ok) throw new Error("Could not load products");
        return response.json();
    })
    .then(list => { products.push(...list); });
