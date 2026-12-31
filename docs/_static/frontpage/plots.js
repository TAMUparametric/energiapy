// Inspector for the saved homepage figures. All positions use SVG viewBox units.
(() => {
  const source = document.getElementById("ep-plot-data");
  if (!source) return;
  const plots = JSON.parse(source.textContent);
  const formatter = digits => new Intl.NumberFormat("en-US", {
    minimumFractionDigits: digits, maximumFractionDigits: digits,
  });
  const amount = formatter(3), currency = formatter(2);
  // Some zero flows come back from the solver as negative zero.
  const fmt = value => amount.format(value === 0 ? 0 : value);

  function add(parent, tag, text) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    parent.append(node);
    return node;
  }

  // Lay the table out once. Pointer movement changes only the values.
  function table(parent, headings = []) {
    const result = add(parent, "table");
    if (headings.length) {
      const header = add(add(result, "thead"), "tr");
      for (const text of headings) add(header, "th", text).scope = "col";
    }
    const body = add(result, "tbody");
    return {
      section(name) {
        const row = add(body, "tr");
        row.className = "ep-service";
        add(row, "th", name).colSpan = headings.length;
      },
      row(name) {
        const tr = add(body, "tr");
        add(tr, "th", name).scope = "row";
        const cells = Array.from({ length: Math.max(1, headings.length - 1) }, () => add(tr, "td"));
        return (...values) => cells.forEach((cell, i) => { cell.textContent = values[i]; });
      },
    };
  }

  // All five figures have linear axes. SVG y increases down the page.
  function scale({ bounds, x, y }) {
    const [left, top, width, height] = bounds;
    const bottom = top + height;
    const dx = width / (x[1] - x[0]);
    const dy = height / (y[1] - y[0]);
    return {
      left, top, height, bottom, dx,
      contains: (u, v) => u >= left && u <= left + width && v >= top && v <= bottom,
      px: value => left + (value - x[0]) * dx,
      py: value => bottom - (value - y[0]) * dy,
      x: u => x[0] + (u - left) / dx,
      y: v => y[0] + (bottom - v) / dy,
    };
  }

  function marker(svg, tag, attributes, className) {
    const node = document.createElementNS(svg.namespaceURI, tag);
    if (className) node.setAttribute("class", className);
    for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value);
    svg.append(node);
  }

  function bar(svg, axis, x, fraction) {
    const width = fraction * axis.dx;
    marker(svg, "rect", { x: axis.px(x) - width / 2, y: axis.top, width, height: axis.height }, "ep-selection");
  }

  function track({ surface, svg, axes }, inspect) {
    function locate(event) {
      const point = new DOMPoint(event.clientX, event.clientY).matrixTransform(svg.getScreenCTM().inverse());
      const axis = axes.find(panel => panel.contains(point.x, point.y));
      if (axis) inspect(axis, point.x, point.y);
    }
    surface.addEventListener("pointermove", event => {
      if (event.pointerType === "mouse") locate(event);
    });
    surface.addEventListener("click", locate);
  }

  function choices(plot, label, labels, initial, draw) {
    const group = add(plot.controls, "div");
    group.className = "ep-choices";
    add(group, "b", label);
    const picks = add(group, "div");
    picks.className = "ep-picks";
    picks.setAttribute("role", "group");
    picks.setAttribute("aria-label", label);
    let current;
    function select(index) {
      if (current === index) return;
      current = index;
      buttons.forEach((button, i) => button.setAttribute("aria-pressed", index === i));
      plot.svg.replaceChildren();
      draw(index);
    }
    const buttons = labels.map((text, i) => {
      const button = add(picks, "button", text);
      button.type = "button";
      button.addEventListener("click", () => select(i));
      button.addEventListener("keydown", event => {
        const target = {ArrowLeft: i - 1, ArrowRight: i + 1, Home: 0, End: labels.length - 1}[event.key];
        if (!buttons[target]) return;
        event.preventDefault();
        buttons[target].focus();
        select(target);
      });
      return button;
    });
    select(initial);
    return select;
  }

  function nearest(xs, x) {
    return xs.reduce((best, value, i) => Math.abs(x - value) < Math.abs(x - xs[best]) ? i : best, 0);
  }

  function storage(plot) {
    const { data, title, readout, svg, axes: [axis] } = plot;
    const hours = [0, ...data.empty.index];
    const results = table(readout, ["Energy (MWh)", "Finish empty", "Keep 3 MWh"]);
    const fields = ["Inventory", "Purchases", "Charge", "Discharge"];
    const rows = fields.map(results.row);
    function value(schedule, index, field) {
      if (!index) return field === "Inventory" ? 0 : null;
      return schedule.values[index - 1][schedule.columns.indexOf(field)];
    }
    const select = choices(plot, "Hour ending", hours, hours.length - 1, i => {
      title.textContent = i ? "End of hour " + hours[i] : "Initial inventory";
      const x = axis.px(hours[i]);
      const cases = [data.empty, data.reserve];
      const levels = new Set(cases.map(c => axis.py(value(c, i, "Inventory"))));
      marker(svg, "path", {d: `M${x} ${Math.min(...levels)}V${axis.bottom}`});
      for (const cy of levels) marker(svg, "circle", { cx: x, cy, r: 3 }, "ep-point");
      fields.forEach((field, j) => {
        const values = cases.map(c => value(c, i, field));
        rows[j](...values.map(v => v === null ? "—" : fmt(v)));
      });
    });
    track(plot, (panel, u) => select(nearest(hours, panel.x(u))));
  }

  function dispatch(plot) {
    const { data, title, readout, svg, axes } = plot;
    const results = table(readout, ["Gas price", "25 CU/MWh", "90 CU/MWh"]);
    const rows = [];
    for (const [service, label] of [["power", "Electricity"], ["heat", "Heat"], ["cooling", "Cooling"]]) {
      results.section(label);
      const low = data.supplies_low[service], high = data.supplies_high[service];
      for (const name of Object.keys(low)) {
        const key = service === "cooling" ? name + " chiller" : name;
        rows.push([results.row(key), low[name], high[name]]);
      }
      rows.push([results.row("User demand"), data.loads[service], data.loads[service]]);
    }
    add(readout, "small", `Four-hour costs are ${currency.format(data.low.cost)} and ${currency.format(data.high.cost)} CU, respectively.`);
    // The two prices share hours 1–4, with one empty position between them.
    const hours = data.hours;
    const shifted = hours.map(hour => hour + hours.length + 1);
    const select = choices(plot, "Hour", hours, 1, i => {
      title.textContent = "Hour " + hours[i] + " · Energy in MWh";
      for (const panel of axes) {
        bar(svg, panel, hours[i], .82);
        bar(svg, panel, shifted[i], .82);
      }
      for (const [set, low, high] of rows) set(fmt(low[i]), fmt(high[i]));
    });
    track(plot, (panel, u) => select(nearest([...hours, ...shifted], panel.x(u)) % hours.length));
  }

  function shipments(plot) {
    const { data: {scenarios}, title, readout, svg, axes } = plot;
    const results = table(readout, ["From", "Rail (t/day)", "Grid (MWh/day)"]);
    const houston = results.row("Houston"), sanDiego = results.row("San Diego");
    const total = results.row("Total sent"), loss = results.row("Lost in transit");
    const cost = add(readout, "small");
    const routes = ["Rail only", "Rail + grid"];
    const select = choices(plot, "Route", routes, 1, i => {
      title.textContent = routes[i];
      for (const panel of axes) bar(svg, panel, i, .76);
      const get = name => scenarios.values[i][scenarios.columns.indexOf(name)];
      houston(fmt(get("houston rail")), fmt(get("houston grid")));
      sanDiego(fmt(get("san_diego rail")), fmt(get("san_diego grid")));
      total(fmt(get("houston rail") + get("san_diego rail")), fmt(get("houston grid") + get("san_diego grid")));
      loss(fmt(get("Hydrogen lost (tonnes)")), fmt(get("Grid losses (MWh)")));
      cost.textContent = "Daily cost of the system is " + currency.format(get("Daily cost")) + " CU.";
    });
    track(plot, (panel, u) => select(nearest([0, 1], panel.x(u))));
  }

  function mobility(plot) {
    const { data, title, readout, svg, axes: [axis] } = plot;
    const results = table(readout);
    const cost = results.row("Annual cost"), delta = results.row("Cost above baseline");
    const emissions = results.row("Annual GWP");
    const labels = data.plotted_x.map(x => Number(x.toFixed(2)) + "%");
    const select = choices(plot, "GWP reduction", labels, 5, i => {
      title.textContent = i ? labels[i] + " reduction in GWP" : "Least-cost design";
      const cx = axis.px(data.plotted_x[i]), cy = axis.py(data.plotted_y[i]);
      marker(svg, "path", {d: `M${cx} ${cy}V${axis.bottom}`});
      marker(svg, "circle", {cx, cy, r: 5}, "ep-point");
      cost(fmt(data.plotted_y[i]) + " billion USD");
      delta(fmt(data.plotted_y[i] - data.plotted_y[0]) + " billion USD");
      emissions(fmt(data.table.values[i][1]) + " Mt CO₂e");
    });
    track(plot, (panel, u) => select(nearest(data.plotted_x, panel.x(u))));
  }

  function hydrogen(plot) {
    const { title, readout, controls, axes: [axis], svg, points } = plot;
    const results = table(readout);
    const required = results.row("Water required"), balance = results.row("Water surplus (+) or deficit (−)");
    const solar = results.row("Solar generation"), wind = results.row("Wind generation");
    const oxygen = results.row("Oxygen released"), cost = results.row("Minimum cost");
    const presets = [...controls.querySelectorAll(".ep-presets button")];
    const demand = document.getElementById("ep-demand"), water = document.getElementById("ep-water");
    const demandSlider = document.getElementById("ep-demand-slider"), waterSlider = document.getElementById("ep-water-slider");

    function update(h, w, editing) {
      // Integer kilograms keep both boundaries exact at the input resolution.
      const kg = Math.round(h * 1000), supply = Math.round(w * 1000);
      const request = kg / 1000, available = supply / 1000;
      const surplus = supply - 9 * kg;
      const feasible = surplus >= 0;
      for (const field of [demand, demandSlider]) if (field !== editing) field.value = request;
      for (const field of [water, waterSlider]) if (field !== editing) field.value = available;
      for (const b of presets) {
        b.setAttribute("aria-pressed", Number(b.dataset.demand) === request && Number(b.dataset.water) === available);
      }
      const cx = axis.px(request), cy = axis.py(available);
      svg.replaceChildren();
      marker(svg, "path", {d: `M${axis.left} ${cy}H${cx}V${available > 13 ? axis.top : axis.bottom}`});
      marker(svg, "circle", {cx, cy, r: 3.3}, feasible ? "ep-point" : "ep-point ep-miss");
      title.classList.toggle("ep-shortage", !feasible);
      required(fmt(9 * request) + " t");
      balance(fmt(surplus / 1000) + " t");
      if (!feasible) {
        title.textContent = "Insufficient water";
        for (const show of [solar, wind, oxygen, cost]) show("—");
        return;
      }
      // The notebook dispatches the cheaper 75 MWh of solar first.
      const electricity = kg / 19;
      const pv = Math.min(75, electricity), remainder = electricity - pv;
      title.textContent = kg === 1425 ? "Solar at capacity" : remainder ? "Solar + wind" : "Solar only";
      solar(fmt(pv) + " MWh");
      wind(fmt(remainder) + " MWh");
      oxygen(fmt(8 * request) + " t");
      cost(currency.format(567 * pv + 990 * remainder + .001 * 9 * request) + " CU");
    }

    for (const [input, slider] of [[demand, demandSlider], [water, waterSlider]]) {
      for (const field of [input, slider]) {
        field.addEventListener("input", () => {
          if (!field.validity.valid || !Number.isFinite(field.valueAsNumber)) return;
          slider.value = field.value;
          update(demandSlider.valueAsNumber, waterSlider.valueAsNumber, field);
        });
      }
      input.addEventListener("blur", () => { input.value = slider.value; });
    }
    for (const b of presets) b.addEventListener("click", () => update(Number(b.dataset.demand), Number(b.dataset.water)));
    const targets = [...points, [1.425, 12.825]];
    track(plot, (panel, u, v) => {
      const hit = targets.find(([h, w]) => Math.hypot(panel.px(h) - u, panel.py(w) - v) < 6);
      if (hit) update(...hit);
      else update(panel.x(u), panel.y(v));
    });
    update(demand.valueAsNumber, water.valueAsNumber);
  }

  const inspectors = { storage_inventory: storage, industrial_dispatch: dispatch,
    regional_shipments: shipments, hydrogen_regions: hydrogen, mobility_frontier: mobility };
  for (const article of document.querySelectorAll("#ep-applications [data-plot]")) {
    const name = article.dataset.plot;
    const controls = article.querySelector(".ep-plot-controls"), readout = article.querySelector(".ep-readout");
    inspectors[name]({
      ...plots[name], axes: plots[name].panels.map(scale),
      surface: article.querySelector(".ep-plot"), svg: article.querySelector(".ep-overlay"),
      controls, readout, title: add(readout, "strong"),
    });
    controls.hidden = readout.hidden = false;
  }
})();
