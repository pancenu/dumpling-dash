// Dumpling Dash front end. Vanilla JS, no build step. -J

let menu = [];
const cart = {}; // item id -> quantity
let pricingConfig = null;
let quoteRequestId = 0;

function money(amount) {
  return "$" + amount.toFixed(2);
}

async function loadMenu() {
  const menuRes = await fetch("/api/menu");
  if (!menuRes.ok) throw new Error("Menu request failed");
  menu = await menuRes.json();
  renderMenu();
  renderCart();

  try {
    const configRes = await fetch("/api/config");
    if (!configRes.ok) throw new Error("Config request failed");
    pricingConfig = await configRes.json();
    document.getElementById("discount-promo").textContent =
      `🎉 ${pricingConfig.discount_rate * 100}% off orders of $${pricingConfig.discount_threshold} or more!`;
  } catch (err) {
    document.getElementById("error").textContent = "Couldn't load pricing information.";
  }
}

function renderMenu() {
  const query = document.getElementById("search").value.trim().toLowerCase();
  const grid = document.getElementById("menu");
  grid.innerHTML = "";

  const visible = menu.filter(
    (item) =>
      item.name.toLowerCase().includes(query) ||
      item.description.toLowerCase().includes(query) ||
      item.tags.some((tag) => tag.toLowerCase().includes(query))
  );

  if (visible.length === 0) {
    grid.innerHTML = `<p class="muted">No dishes match “${query}”.</p>`;
    return;
  }

  for (const item of visible) {
    const card = document.createElement("article");
    card.className = "card" + (item.available === false ? " sold-out" : "");
    card.innerHTML = `
      <div class="card-art" style="background:${item.color}">${item.emoji}</div>
      <div class="card-body">
        <h3>${item.name}</h3>
        <p>${item.description}</p>
        <div class="tags">${item.tags.map((t) => `<span class="tag">${t}</span>`).join("")}</div>
        <div class="card-foot">
          <span class="price">${money(item.price)}</span>
          ${item.available === false ? '<span class="badge">Sold out</span>' : ""}
          <button class="btn add" data-id="${item.id}" ${item.available === false ? "disabled" : ""}>Add</button>
        </div>
      </div>`;
    grid.appendChild(card);
  }
}

function addToCart(id) {
  cart[id] = (cart[id] || 0) + 1;
  renderCart();
}

function setQuantity(id, value) {
  const qty = Number(value);
  if (!Number.isInteger(qty) || qty < 1) {
    delete cart[id];
  } else {
    cart[id] = qty;
  }
  renderCart();
}

async function renderCart() {
  const list = document.getElementById("cart-lines");
  list.innerHTML = "";
  const ids = Object.keys(cart);
  document.getElementById("cart-empty").hidden = ids.length > 0;

  for (const id of ids) {
    const item = menu.find((m) => m.id === id);
    const li = document.createElement("li");
    li.innerHTML = `
      <span class="line-name">${item.name}</span>
      <input class="qty" type="number" min="1" max="50" step="1" value="${cart[id]}" data-id="${id}" aria-label="Quantity of ${item.name}">
      <span class="line-price">${money(item.price * cart[id])}</span>
      <button class="remove" data-id="${id}" aria-label="Remove ${item.name}">×</button>`;
    list.appendChild(li);
  }

  const requestId = ++quoteRequestId;
  if (ids.length === 0) {
    updateTotals({ subtotal: 0, discount: 0, tax: 0, total: 0 });
    return;
  }

  try {
    const res = await fetch("/api/quote", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        lines: ids.map((id) => ({ id, qty: cart[id] })),
      }),
    });
    if (!res.ok) throw new Error("Quote request failed");
    const quote = await res.json();
    if (requestId === quoteRequestId) updateTotals(quote);
  } catch (err) {
    if (requestId === quoteRequestId) {
      document.getElementById("error").textContent = "Couldn't calculate your total.";
    }
  }
}

function updateTotals(q) {
  document.getElementById("subtotal").textContent = money(q.subtotal);
  document.getElementById("discount").textContent = "−" + money(q.discount);
  document.getElementById("tax").textContent = money(q.tax);
  document.getElementById("total").textContent = money(q.total);
}

async function checkout() {
  const error = document.getElementById("error");
  error.textContent = "";

  const lines = Object.entries(cart).map(([id, qty]) => ({ id, qty }));
  if (lines.length === 0) {
    error.textContent = "Your order is empty.";
    return;
  }

  const res = await fetch("/api/orders", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      customer: document.getElementById("customer").value.trim() || "Guest",
      lines,
    }),
  });
  const data = await res.json();

  if (!res.ok) {
    error.textContent = data.error || "Something went wrong.";
    return;
  }
  window.location.href = `confirm.html?id=${data.id}`;
}

document.getElementById("search").addEventListener("input", renderMenu);

document.getElementById("menu").addEventListener("click", (e) => {
  const btn = e.target.closest("button.add");
  if (btn && !btn.disabled) addToCart(btn.dataset.id);
});

document.getElementById("cart-lines").addEventListener("change", (e) => {
  if (e.target.classList.contains("qty")) setQuantity(e.target.dataset.id, e.target.value);
});

document.getElementById("cart-lines").addEventListener("click", (e) => {
  if (e.target.classList.contains("remove")) setQuantity(e.target.dataset.id, 0);
});

document.getElementById("checkout").addEventListener("click", checkout);

if (new Date().getDay() === 2) {
  document.getElementById("tuesday").hidden = false;
}

loadMenu();
