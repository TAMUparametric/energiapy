(() => {
  // Third-party badge services can be unavailable. Preserve a usable text
  // link without displaying a cached version, download count or CI result.
  document.querySelectorAll(".ep-badges img").forEach(badge => {
    const link = badge.parentElement;
    const fallback = () => {
      link.classList.add("ep-badge-label");
      link.textContent = badge.alt === "DOI" ? "DOI " + link.pathname.slice(1) : badge.alt;
    };
    badge.addEventListener("error", fallback, { once: true });
    if (badge.complete && !badge.naturalWidth) fallback();
  });

  const network = document.getElementById("ep-network");
  const flows = document.getElementById("ep-flows");
  const descriptions = [
    "Solar and wind farms supply electricity. The electrolyzer consumes electricity and water to produce hydrogen and oxygen.",
    "The solar farm, wind farm and electrolyzer are the three processes.",
    "All three processes share one site and one electricity balance.",
    "The minimum hydrogen delivery is two tonnes.",
    "Solar supplies 75 MWh and wind supplies 30.263 MWh. The electrolyzer uses 18 tonnes of water to produce two tonnes of hydrogen and 16 tonnes of oxygen.",
  ];

  // Size labels and process boxes independently of the length of the paths.
  // This keeps the diagram legible as the page or the sidebar changes width.
  function drawNetwork() {
    const w = Math.round(network.getBoundingClientRect().width);
    if (!w) return;
    const narrow = w < 700;
    const h = narrow ? 358 : 257;
    network.setAttribute("viewBox", `0 0 ${w} ${h}`);
    network.setAttribute("height", h);

    const draw = document.createDocumentFragment();
    function shape(tag, attributes, text) {
      const node = document.createElementNS(network.namespaceURI, tag);
      for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
      if (text) node.textContent = text;
      draw.append(node);
    }
    function label(x, y, text, kind = "ep-resource-label", anchor = "middle") {
      shape("text", { x, y, class: kind, "text-anchor": anchor }, text);
    }
    function process(x, y, width, height, name, kind) {
      shape("rect", { x, y, width, height, class: `ep-panel ep-${kind}` });
      shape("rect", {
        x: x + 1, y: y + 1, width: width - 2, height: height - 2,
        fill: `url(#ep-${kind}-pattern)`,
      });
      shape("rect", {
        x: x + 7, y: y + height / 2 - 14, width: width - 14, height: 29,
        fill: "var(--ep-paper)",
      });
      label(x + width / 2, y + height / 2 + 7, name, `ep-node-label ep-${kind}`);
    }
    function line(d, kind = "neutral") {
      shape("path", { d, class: `ep-line ep-${kind}` });
    }
    function output(x, y) {
      label(x, y, "Hydrogen", "ep-resource-label ep-product");
      label(x, y, "Hydrogen ≥ 2 t", "ep-resource-label ep-target");
    }
    shape("rect", { class: "ep-site", x: 2, y: 19, width: w - 4, height: h - 24 });
    label(w - 5, 13, "One shared site", "ep-site-label", "end");

    if (narrow) {
      const center = w / 2;
      const solar = Math.max(67, w * 0.235);
      const wind = w - solar;
      const side = (center - 62) / 2 + 3;
      label(solar, 41, "Solar electricity", "ep-resource-label ep-solar");
      label(wind, 41, "Wind electricity", "ep-resource-label ep-wind");
      line(`M${solar} 46V72`, "solar");
      line(`M${wind} 46V72`, "wind");
      process(solar - 57, 76, 114, 50, "Solar farm", "solar");
      process(wind - 57, 76, 114, 50, "Wind farm", "wind");
      line(`M${solar - 10} 126V164H${wind + 10}V126`, "join");
      label(solar, 151, "75 MWh", "solved", "start");
      label(wind, 151, "30.263 MWh", "solved", "end");
      line(`M${center} 164V213`);
      label(center + 10, 184, "Electricity", "ep-resource-label", "start");
      label(center + 10, 208, "105.263 MWh", "solved", "start");
      process(center - 62, 216, 124, 52, "Electrolyzer", "hydrogen");
      line(`M12 242H${center - 65}`, "water");
      label(side, 231, "Water");
      label(side, 264, "18 t", "solved");
      line(`M${center + 62} 242H${w - 12}`, "oxygen");
      label(w - side, 231, "Oxygen");
      label(w - side, 264, "16 t", "solved");
      line(`M${center} 268V301`, "goal");
      output(center, 322);
      label(center, 346, "2 t", "solved");
    } else {
      const farmX = Math.max(102, w * 0.153);
      const farmWidth = w < 800 ? 124 : 139;
      const junction = farmX + farmWidth + Math.max(22, w * 0.046);
      const plantX = Math.round(w * 0.563);
      const plantWidth = w < 800 ? 144 : 163;
      const center = plantX + plantWidth / 2;
      const power = (junction + plantX) / 2;
      const end = w - 19;
      const product = (plantX + plantWidth + end) / 2;
      const inputX = farmX / 2 + 1;
      label(inputX, 36, "Solar", "ep-resource-label ep-solar");
      label(inputX, 58, "electricity", "ep-resource-label ep-solar");
      label(inputX, 152, "Wind", "ep-resource-label ep-wind");
      label(inputX, 174, "electricity", "ep-resource-label ep-wind");
      line(`M17 67H${farmX - 4}`, "solar");
      line(`M17 183H${farmX - 4}`, "wind");
      process(farmX, 38, farmWidth, 58, "Solar farm", "solar");
      process(farmX, 154, farmWidth, 58, "Wind farm", "wind");
      line(`M${farmX + farmWidth} 67H${junction}V183H${farmX + farmWidth}`, "join");
      label(farmX + farmWidth / 2, 119, "75 MWh", "solved");
      label(farmX + farmWidth / 2, 235, "30.263 MWh", "solved");
      line(`M${junction} 125H${plantX - 4}`);
      label(power, 111, "Electricity");
      label(power, 149, "105.263 MWh", "solved");
      process(plantX, 94, plantWidth, 62, "Electrolyzer", "hydrogen");
      line(`M${center} 204V160`, "water");
      label(center, 225, "Water");
      label(center, 249, "18 t", "solved");
      line(`M${center} 94V61`, "oxygen");
      label(center, 51, "Oxygen");
      label(center, 25, "16 t", "solved");
      line(`M${plantX + plantWidth} 125H${end}`, "goal");
      output(product, 111);
      label(product, 149, "2 t", "solved");
    }
    flows.replaceChildren(draw);
  }

  const steps = [...document.querySelectorAll(".ep-step")];
  const lessons = document.querySelectorAll(".ep-lesson");
  const next = document.getElementById("ep-next");
  const model = document.getElementById("ep-model");
  let stage = 0;

  function select(index, scroll = true) {
    stage = index;
    steps.forEach((button, i) => {
      button.setAttribute("aria-pressed", i === stage);
      lessons[i].hidden = i !== stage;
    });
    network.dataset.stage = stage;
    document.getElementById("ep-network-desc").textContent = descriptions[stage];
    const following = steps[stage + 1]?.lastChild.textContent || "Represent Systems";
    next.textContent = following + " →";
    if (scroll && model.getBoundingClientRect().top < -15) model.scrollIntoView();
  }

  steps.forEach((button, index) => {
    button.addEventListener("click", () => select(index));
    button.addEventListener("keydown", event => {
      const count = steps.length;
      const target = {
        ArrowLeft: (index + count - 1) % count,
        ArrowRight: (index + 1) % count,
        Home: 0,
        End: count - 1,
      }[event.key];
      if (target === undefined) return;
      event.preventDefault();
      steps[target].focus({ preventScroll: true });
      select(target);
    });
  });
  next.addEventListener("click", () => {
    if (stage + 1 < steps.length) {
      select(stage + 1);
      steps[stage].focus({ preventScroll: true });
    } else {
      const section = document.getElementById("ep-representation");
      section.focus({ preventScroll: true });
      section.scrollIntoView();
    }
  });

  select(0, false);
  new ResizeObserver(drawNetwork).observe(network);

  // Figure links open the vector export when a dialog isn't available.
  const dialog = document.getElementById("ep-figure-dialog");
  if (dialog.showModal) {
    const full = document.getElementById("ep-full-figure");
    document.querySelectorAll(".ep-figure-button").forEach(link => {
      link.setAttribute("aria-haspopup", "dialog");
      link.addEventListener("click", event => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        const article = link.closest("article");
        const image = article.querySelector("img");
        full.src = image.src;
        full.alt = image.alt;
        full.width = Number(image.getAttribute("width"));
        full.height = Number(image.getAttribute("height"));
        document.getElementById("ep-figure-dialog-title").textContent = article.querySelector("h3").textContent;
        document.getElementById("ep-full-caption").textContent = article.querySelector("figcaption").textContent;
        dialog.showModal();
        full.parentElement.scrollTo(0, 0);
      });
    });
    dialog.addEventListener("click", event => {
      if (event.target === dialog) dialog.close();
    });
  }
})();
