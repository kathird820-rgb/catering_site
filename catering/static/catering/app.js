// Home page: live cost per package from guest count
(function () {
  const slider = document.getElementById("guests");
  const dataEl = document.getElementById("package-data");
  if (slider && dataEl) {
    const pkgs = JSON.parse(dataEl.textContent);
    const out = document.getElementById("guests-out");
    const fmt = n => "₹" + n.toLocaleString("en-IN");
    function update() {
      const g = +slider.value;
      out.textContent = g;
      pkgs.forEach(p => {
        const card = document.querySelector(`.package[data-id="${p.id}"]`);
        if (!card) return;
        const total = card.querySelector("[data-total]");
        const ok = g >= p.min;
        total.textContent = ok ? fmt(g * p.price) : `Needs ${p.min}+ guests`;
        total.classList.toggle("muted", !ok);
        card.querySelector("[data-book]").href = `/book/?package=${p.id}&guests=${Math.max(g, p.min)}`;
      });
    }
    slider.addEventListener("input", update);
    update();
  }

  // Menu page: category + veg filters
  const filters = document.getElementById("filters");
  if (filters) {
    let cat = "all", vegOnly = false;
    const dishes = document.querySelectorAll(".dish");
    filters.addEventListener("click", e => {
      const b = e.target.closest(".chip");
      if (!b) return;
      if (b.dataset.veg) { vegOnly = !vegOnly; b.classList.toggle("active", vegOnly); }
      else {
        cat = b.dataset.cat;
        filters.querySelectorAll(".chip[data-cat]").forEach(c => c.classList.toggle("active", c === b));
      }
      dishes.forEach(d => {
        d.hidden = (cat !== "all" && d.dataset.cat !== cat) || (vegOnly && d.dataset.veg !== "1");
      });
    });
  }
})();
if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
  document.querySelectorAll(".package").forEach(card => {
    card.addEventListener("mousemove", e => {
      const r = card.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width - 0.5;
      const y = (e.clientY - r.top) / r.height - 0.5;
      card.style.transform = `perspective(800px) rotateY(${x * 10}deg) rotateX(${-y * 10}deg) translateY(-4px)`;
    });
    card.addEventListener("mouseleave", () => (card.style.transform = ""));
  });
}
if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
  document.querySelectorAll(".package").forEach(card => {
    card.addEventListener("mousemove", e => {
      const r = card.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
      card.style.transform = `perspective(800px) rotateY(${x * 10}deg) rotateX(${-y * 10}deg) translateY(-4px)`;
    });
    card.addEventListener("mouseleave", () => (card.style.transform = ""));
  });
}