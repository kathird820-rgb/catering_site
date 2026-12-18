(function () {
  const pkg = document.getElementById("c-pkg");
  const guestsEl = document.getElementById("c-guests");
  if (!pkg || !guestsEl) return;

  const GST = 0.05;
  const $ = id => document.getElementById(id);
  const fmt = n => "₹" + Math.round(n).toLocaleString("en-IN");
  let shown = 0;

  function tween(to) {
    const from = shown, start = performance.now();
    function step(t) {
      const k = Math.min(1, (t - start) / 300);
      shown = from + (to - from) * k;
      $("total").textContent = fmt(shown);
      if (k < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  function update() {
    const guests = Math.max(1, parseInt(guestsEl.value) || 1);
    const opt = pkg.selectedOptions[0];
    const price = opt ? +opt.dataset.price : 0;
    const min = opt ? +opt.dataset.min : 0;
    const billed = Math.max(guests, min);
    const lines = [];

    if (opt) lines.push([`${opt.textContent.split("·")[0].trim()} × ${billed}`, billed * price]);
    document.querySelectorAll(".extra:checked").forEach(c => {
      const p = +c.dataset.price, t = c.dataset.type;
      if (t === "guest") lines.push([`${c.dataset.label} × ${billed}`, p * billed]);
      else if (t === "staff") {
        const n = Math.ceil(billed / 25);
        lines.push([`Serving staff × ${n}`, p * n]);
      } else lines.push([c.dataset.label, p]);
    });

    const ul = $("lines");
    ul.replaceChildren();
    lines.forEach(([label, amt]) => {
      const li = document.createElement("li");
      const a = document.createElement("span"), b = document.createElement("b");
      a.textContent = label; b.textContent = fmt(amt);
      li.append(a, b); ul.append(li);
    });

    const sub = lines.reduce((s, l) => s + l[1], 0);
    const gst = sub * GST, total = sub + gst;
    $("sub").textContent = fmt(sub);
    $("gst").textContent = fmt(gst);
    $("per").textContent = `About ${fmt(total / billed)} per guest`;
    tween(total);

    const warn = $("warn");
    warn.hidden = guests >= min;
    if (guests < min) warn.textContent = `This package starts at ${min} guests, so the estimate uses ${min}.`;

    const id = opt ? opt.value : "";
    $("bookbtn").href = `/book/?package=${id}&guests=${billed}`;
  }

  $("g-minus").addEventListener("click", () => { guestsEl.value = Math.max(1, (+guestsEl.value || 1) - 10); update(); });
  $("g-plus").addEventListener("click", () => { guestsEl.value = (+guestsEl.value || 0) + 10; update(); });
  guestsEl.addEventListener("input", update);
  pkg.addEventListener("change", update);
  document.querySelectorAll(".extra").forEach(c => c.addEventListener("change", update));
  update();
})();