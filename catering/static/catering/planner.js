(function () {
  const hall = document.getElementById("hall");
  if (!hall) return;
  const W = 820, H = 560, KEY = "bl-seating-plan";
  const TYPES = {
    round10: { kind: "round", seats: 10, w: 70, h: 70 },
    round8: { kind: "round", seats: 8, w: 62, h: 62 },
    rect8: { kind: "rect", seats: 8, w: 120, h: 46 },
    long12: { kind: "rect", seats: 12, w: 180, h: 46 },
    stage: { kind: "deco", w: 260, h: 70, label: "Stage" },
    dance: { kind: "deco", w: 150, h: 120, label: "Dance floor" },
    buffet: { kind: "deco", w: 200, h: 40, label: "Buffet" },
    plant: { kind: "deco", w: 30, h: 30, label: "" },
  };
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const isTable = it => TYPES[it.type].kind !== "deco";
  const names = it => it.guests.split("\n").map(s => s.trim()).filter(Boolean);
  const find = id => items.find(i => i.id === id);

  let items = [], selected = null;
  try { items = JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) {}
  if (!items.length) {
    items = [
      { id: 1, type: "stage", x: 280, y: 24, name: "", seats: 0, guests: "" },
      { id: 2, type: "round10", x: 70, y: 170, name: "Table 1", seats: 10, guests: "" },
      { id: 3, type: "round10", x: 260, y: 170, name: "Table 2", seats: 10, guests: "" },
      { id: 4, type: "round10", x: 450, y: 170, name: "Table 3", seats: 10, guests: "" },
      { id: 5, type: "round10", x: 640, y: 170, name: "Table 4", seats: 10, guests: "" },
    ];
  }

  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(items)); $("status").textContent = "Saved"; }
    catch (e) { $("status").textContent = "Could not save"; }
  }

  function chair(it, t, i) {
    const c = document.createElement("i");
    c.className = "ch" + (i < names(it).length ? " on" : "");
    if (t.kind === "round") {
      const a = (2 * Math.PI * i) / it.seats - Math.PI / 2, r = t.w / 2 + 10;
      c.style.left = t.w / 2 + r * Math.cos(a) - 7 + "px";
      c.style.top = t.h / 2 + r * Math.sin(a) - 7 + "px";
    } else {
      const n = Math.ceil(it.seats / 2), j = Math.floor(i / 2);
      c.style.left = ((j + 0.5) / n) * t.w - 7 + "px";
      c.style.top = i % 2 === 0 ? "-18px" : t.h + 4 + "px";
    }
    return c;
  }

  function stats() {
    const tb = items.filter(isTable);
    $("n-tables").textContent = tb.length;
    $("n-seats").textContent = tb.reduce((s, i) => s + i.seats, 0);
    $("n-guests").textContent = tb.reduce((s, i) => s + names(i).length, 0);
  }

  function render() {
    hall.replaceChildren();
    items.forEach(it => {
      const t = TYPES[it.type], el = document.createElement("div");
      el.className = `it ${t.kind} ${it.type}` + (it.id === selected ? " sel" : "");
      el.dataset.id = it.id;
      el.style.cssText = `left:${it.x}px;top:${it.y}px;width:${t.w}px;height:${t.h}px`;
      const tb = document.createElement("div");
      tb.className = "tb";
      tb.textContent = isTable(it) ? it.name : t.label;
      el.append(tb);
      if (isTable(it)) for (let i = 0; i < it.seats; i++) el.append(chair(it, t, i));
      hall.append(el);
    });
    stats();
  }

  function checkCap(it) {
    const over = names(it).length - it.seats;
    $("f-warn").hidden = over <= 0;
    if (over > 0) $("f-warn").textContent = `${over} guest${over > 1 ? "s" : ""} over capacity. Add seats or move someone.`;
  }

  function showSide() {
    const it = find(selected);
    $("side-empty").hidden = !!it;
    $("side-form").hidden = !it;
    if (!it) return;
    $("f-table").hidden = !isTable(it);
    if (isTable(it)) {
      $("f-name").value = it.name;
      $("f-seats").value = it.seats;
      $("f-guests").value = it.guests;
      checkCap(it);
    }
  }

  function select(id) {
    selected = id;
    hall.querySelectorAll(".it").forEach(e => e.classList.toggle("sel", +e.dataset.id === id));
    showSide();
  }

  function add(type) {
    const t = TYPES[type], n = items.length;
    const it = {
      id: Date.now() + n, type,
      x: clamp(300 + (n % 6) * 28, 24, W - t.w - 24),
      y: clamp(200 + (n % 6) * 28, 24, H - t.h - 24),
      name: "", seats: t.seats || 0, guests: "",
    };
    if (isTable(it)) it.name = "Table " + (items.filter(isTable).length + 1);
    items.push(it);
    render(); select(it.id); save();
  }

  $("pal").addEventListener("click", e => {
    const b = e.target.closest("[data-add]");
    if (b) add(b.dataset.add);
  });

  hall.addEventListener("pointerdown", e => {
    const el = e.target.closest(".it");
    if (!el) return select(null);
    const it = find(+el.dataset.id), t = TYPES[it.type];
    select(it.id);
    const r = hall.getBoundingClientRect();
    const dx = e.clientX - r.left - it.x, dy = e.clientY - r.top - it.y;
    const move = ev => {
      it.x = clamp(ev.clientX - r.left - dx, 24, W - t.w - 24);
      it.y = clamp(ev.clientY - r.top - dy, 24, H - t.h - 24);
      el.style.left = it.x + "px";
      el.style.top = it.y + "px";
    };
    const up = () => {
      document.removeEventListener("pointermove", move);
      document.removeEventListener("pointerup", up);
      save();
    };
    document.addEventListener("pointermove", move);
    document.addEventListener("pointerup", up);
  });

  $("f-name").addEventListener("input", e => { const it = find(selected); it.name = e.target.value; render(); save(); });
  $("f-guests").addEventListener("input", e => { const it = find(selected); it.guests = e.target.value; render(); checkCap(it); save(); });
  function setSeats(d) {
    const it = find(selected);
    it.seats = clamp(it.seats + d, 2, 16);
    $("f-seats").value = it.seats;
    render(); checkCap(it); save();
  }
  $("seat-minus").addEventListener("click", () => setSeats(-1));
  $("seat-plus").addEventListener("click", () => setSeats(1));
  $("del").addEventListener("click", () => { items = items.filter(i => i.id !== selected); select(null); render(); save(); });
  $("clear").addEventListener("click", () => {
    if (confirm("Remove everything from the plan?")) { items = []; select(null); render(); save(); }
  });
  $("print").addEventListener("click", () => window.print());

  render();
  showSide();
})();