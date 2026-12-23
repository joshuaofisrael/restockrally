(function () {
  var dataEl = document.getElementById("size-chart-data");
  var form = document.getElementById("size-tool");
  if (!dataEl || !form) return;
  var DATA = JSON.parse(dataEl.textContent);
  var KEY = "rr-saved-size";
  var BRAND = { nike: "Nike", adidas: "adidas", newbalance: "New Balance" };
  var CAT = { men: "Men's", women: "Women's", kids: "Kids/GS" };

  function $(id) { return document.getElementById(id); }
  function cat() {
    var el = form.querySelector('input[name="cat"]:checked');
    return el ? el.value : "men";
  }
  function mode() {
    var el = form.querySelector('input[name="mode"]:checked');
    return el ? el.value : "length";
  }
  function rows(brand, category) { return DATA.charts[brand][category] || []; }
  function fmt(n) {
    if (Math.abs(n - Math.round(n)) < 1e-9) return String(Math.round(n));
    return String(Math.round(n * 10) / 10);
  }
  function pick(list, cm) {
    if (!list.length) return null;
    if (cm + 1e-9 < list[0].cm) return { row: list[0], note: "short" };
    for (var i = 0; i < list.length; i++) {
      if (list[i].cm + 1e-9 >= cm) {
        return { row: list[i], note: list[i].cm - cm > 0.05 ? "between" : "match" };
      }
    }
    return { row: list[list.length - 1], note: "long" };
  }
  function findSize(list, size) {
    var want = String(size || "").trim().toLowerCase().replace(/\s+/g, "");
    for (var i = 0; i < list.length; i++) {
      if (String(list[i].size).trim().toLowerCase().replace(/\s+/g, "") === want) return list[i];
    }
    return null;
  }
  function bits(brand, category, row) {
    var out = ["US " + row.size];
    if (row.uk) out.push("UK " + row.uk);
    if (row.eu) out.push("EU " + row.eu);
    if (brand === "nike" && row.box_cm) out.push("box CM/JP " + row.box_cm);
    if (brand === "adidas" && row.jp) out.push("JP " + row.jp);
    out.push("chart length " + fmt(row.cm) + " cm");
    if (category === "men" && row.women) out.push("women's " + row.women + " on this chart");
    if (category === "women" && row.men) out.push("men's " + row.men + " on this chart");
    return out;
  }
  function noteText(note) {
    if (note === "between") return "The foot sits between two listed lengths, so this is the next size up.";
    if (note === "short") return "This foot is shorter than the first length on the chart, so the smallest listed size is shown.";
    if (note === "long") return "This foot is longer than the last length on the chart, so the largest listed size is shown.";
    return "The measured length matches this chart row.";
  }
  function readCm() {
    var cm = parseFloat($("foot-cm").value);
    var inch = parseFloat($("foot-in").value);
    if (!isNaN(cm) && cm > 0) return cm;
    if (!isNaN(inch) && inch > 0) return Math.round(inch * 2.54 * 10) / 10;
    return NaN;
  }
  function syncMode() {
    var known = mode() === "known";
    $("length-fields").hidden = known;
    $("known-fields").hidden = !known;
  }
  function setStatus(msg) { $("tool-status").textContent = msg || ""; }

  function convert() {
    var category = cat();
    var cm;
    var source = "";
    if (mode() === "known") {
      var brand = $("known-brand").value;
      var size = $("known-size").value;
      var row = findSize(rows(brand, category), size);
      if (!row) {
        setStatus("That size is not on the " + BRAND[brand] + " " + CAT[category] + " chart used here. Check the size label, including C, Y or k if it is a kids' size.");
        $("results").hidden = true;
        $("share-preview").hidden = true;
        return null;
      }
      cm = row.cm;
      source = BRAND[brand] + " " + CAT[category] + " " + row.size + " is listed at " + fmt(cm) + " cm on that brand's chart.";
    } else {
      cm = readCm();
      if (isNaN(cm)) {
        setStatus("Enter the longer foot length in centimeters or inches.");
        $("results").hidden = true;
        $("share-preview").hidden = true;
        return null;
      }
      source = "Longer foot length used: " + fmt(cm) + " cm (" + fmt(cm / 2.54) + " in).";
    }
    var result = { cat: category, cm: cm, source: source, brands: {} };
    ["nike", "adidas", "newbalance"].forEach(function (brand) {
      result.brands[brand] = pick(rows(brand, category), cm);
    });
    render(result);
    writeUrl(result);
    return result;
  }

  function render(result) {
    setStatus(result.source);
    var html = "<h2>Comparison</h2><p>" + result.source + " Category: " + CAT[result.cat] + ".</p><div class='brand-cards'>";
    ["nike", "adidas", "newbalance"].forEach(function (brand) {
      var hit = result.brands[brand];
      if (!hit || !hit.row) return;
      html += "<article class='brand-card'><h3>" + BRAND[brand] + "</h3><p class='brand-size'>US " + hit.row.size + "</p><p>" + bits(brand, result.cat, hit.row).join(" · ") + "</p><p class='small'>" + noteText(hit.note) + "</p><p class='small'>" + DATA.widths[brand][result.cat] + "</p></article>";
    });
    html += "</div><p class='small'>Charts checked " + DATA.checkedLabel + ". Individual models still vary in fit. Nike box CM/JP is not foot length.</p>";
    $("results").innerHTML = html;
    $("results").hidden = false;
    $("share-text").textContent = cardText(result);
    $("share-preview").hidden = false;
  }

  function cardText(result) {
    var lines = [
      "RestockRally size card",
      result.source,
      "Category: " + CAT[result.cat]
    ];
    ["nike", "adidas", "newbalance"].forEach(function (brand) {
      var hit = result.brands[brand];
      if (hit && hit.row) lines.push(BRAND[brand] + ": " + bits(brand, result.cat, hit.row).join(", "));
    });
    lines.push("Charts checked " + DATA.checkedLabel + ". Fit still varies by model.");
    lines.push(location.origin + "/size-converter/?cm=" + encodeURIComponent(fmt(result.cm)) + "&cat=" + encodeURIComponent(result.cat));
    return lines.join("\n");
  }

  function writeUrl(result) {
    if (!window.history || !history.replaceState) return;
    var q = "?cm=" + encodeURIComponent(fmt(result.cm)) + "&cat=" + encodeURIComponent(result.cat);
    history.replaceState(null, "", "/size-converter/" + q);
  }

  function save(result) {
    try {
      localStorage.setItem(KEY, JSON.stringify({
        cat: result.cat, cm: result.cm, mode: mode(),
        brand: $("known-brand").value, size: $("known-size").value,
        inch: $("foot-in").value, savedAt: new Date().toISOString()
      }));
      $("saved-note").hidden = false;
      $("saved-note").textContent = "Saved on this device. The size stays in this browser and is not sent to RestockRally.";
    } catch (e) {
      setStatus("This browser blocked local storage, so the size could not be saved.");
    }
  }

  function loadSaved() {
    try { return JSON.parse(localStorage.getItem(KEY) || "null"); } catch (e) { return null; }
  }

  function applyQuery() {
    var q = new URLSearchParams(location.search);
    if (q.get("cat") && form.querySelector('input[name="cat"][value="' + q.get("cat") + '"]')) {
      form.querySelector('input[name="cat"][value="' + q.get("cat") + '"]').checked = true;
    }
    if (q.get("cm")) {
      form.querySelector('input[name="mode"][value="length"]').checked = true;
      $("foot-cm").value = q.get("cm");
    }
  }

  function copyCard() {
    var text = $("share-text").textContent;
    if (!text) { setStatus("Compare sizes first, then copy the card."); return; }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { setStatus("Conversion card copied."); }, function () { fallbackCopy(text); });
    } else fallbackCopy(text);
  }
  function fallbackCopy(text) {
    var ta = document.createElement("textarea");
    ta.value = text; document.body.appendChild(ta); ta.select();
    try { document.execCommand("copy"); setStatus("Conversion card copied."); }
    catch (e) { setStatus("Copy failed. Select the card text and copy it yourself."); }
    document.body.removeChild(ta);
  }
  function shareCard() {
    var text = $("share-text").textContent;
    if (!text) { setStatus("Compare sizes first, then share the card."); return; }
    if (navigator.share) {
      navigator.share({ title: "RestockRally size card", text: text, url: location.href }).catch(function () {});
    } else copyCard();
  }

  form.addEventListener("change", function (ev) {
    if (ev.target && ev.target.name === "mode") syncMode();
  });
  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    convert();
  });
  $("foot-cm").addEventListener("input", function () { if (this.value) $("foot-in").value = ""; });
  $("foot-in").addEventListener("input", function () { if (this.value) $("foot-cm").value = ""; });
  $("save-size").addEventListener("click", function () {
    var result = convert();
    if (result) save(result);
  });
  $("copy-card").addEventListener("click", copyCard);
  $("share-card").addEventListener("click", shareCard);

  applyQuery();
  var saved = loadSaved();
  if (saved && !$("foot-cm").value) {
    if (saved.cat && form.querySelector('input[name="cat"][value="' + saved.cat + '"]')) {
      form.querySelector('input[name="cat"][value="' + saved.cat + '"]').checked = true;
    }
    if (saved.mode === "known") {
      form.querySelector('input[name="mode"][value="known"]').checked = true;
      $("known-brand").value = saved.brand || "nike";
      $("known-size").value = saved.size || "";
    } else if (saved.cm) {
      $("foot-cm").value = saved.cm;
    }
    $("saved-note").hidden = false;
    $("saved-note").textContent = "Loaded the size saved on this device.";
  }
  syncMode();
  if ($("foot-cm").value || $("known-size").value) convert();
})();
