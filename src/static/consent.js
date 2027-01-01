/* RestockRally cookie banner (Consent Mode v2).
   Conservative gate: gtag.js and Cloudflare Web Analytics load only after Accept.
   Reject, withdraw, no choice, and Sec-GPC: 1 do not load those scripts.
   page_location is stripped to origin+pathname (no query string). */
(function () {
  var KEY = "rr-analytics-consent";
  var KEY2 = "mtm-analytics-consent";
  var CF_TOKEN = "eac63f2b5dbc4539a2d95249baab6472";

  function read() {
    try { return localStorage.getItem(KEY) || localStorage.getItem(KEY2); } catch (e) { return null; }
  }
  function save(v) {
    try { localStorage.setItem(KEY, v); localStorage.setItem(KEY2, v); } catch (e) {}
  }
  function gtagSafe() {
    if (typeof window.gtag === "function") window.gtag.apply(null, arguments);
  }
  function cleanPageLocation() {
    try { return location.origin + location.pathname; } catch (e) { return undefined; }
  }
  function gpcDenied() {
    try {
      if (navigator.globalPrivacyControl === true) return true;
      if (typeof navigator.globalPrivacyControl === "string" && navigator.globalPrivacyControl === "1") return true;
    } catch (e) {}
    return false;
  }
  function loadCfBeacon() {
    if (window.__rrCfLoaded) return;
    if (!CF_TOKEN) return;
    window.__rrCfLoaded = true;
    var s = document.createElement("script");
    s.defer = true;
    s.src = "https://static.cloudflareinsights.com/beacon.min.js";
    s.setAttribute("data-cf-beacon", JSON.stringify({ token: CF_TOKEN }));
    document.head.appendChild(s);
  }
  function loadGa() {
    if (window.__rrGaLoaded) return;
    var id = window.__rrGaId;
    if (!id || /^G-X+$/.test(id)) return;
    window.__rrGaLoaded = true;
    window.dataLayer = window.dataLayer || [];
    if (typeof window.gtag !== "function") window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("set", "ads_data_redaction", true);
    window.gtag("set", "url_passthrough", false);
    window.gtag("consent", "update", {
      analytics_storage: "granted",
      ad_storage: "denied",
      ad_user_data: "denied",
      ad_personalization: "denied"
    });
    window.gtag("js", new Date());
    var cfg = {
      allow_google_signals: false,
      allow_ad_personalization_signals: false,
      anonymize_ip: true
    };
    var loc = cleanPageLocation();
    if (loc) cfg.page_location = loc;
    window.gtag("config", id, cfg);
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(id);
    document.head.appendChild(s);
    loadCfBeacon();
  }
  function clearGaCookies() {
    var host = location.hostname.replace(/^www\./, "");
    document.cookie.split(";").forEach(function (c) {
      var name = c.split("=")[0].trim();
      if (name === "_ga" || name.indexOf("_ga_") === 0) {
        ["", "; domain=." + host, "; domain=" + host].forEach(function (d) {
          document.cookie = name + "=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/" + d;
        });
      }
    });
  }
  var css =
    "#mtm-consent{position:fixed;left:0;right:0;bottom:0;z-index:50;background:#fff;color:#111;border-top:2px solid #111827;box-shadow:0 -2px 8px rgba(0,0,0,.12);padding:.75rem 1rem;font:15px/1.45 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}" +
    "#mtm-consent .in{max-width:64rem;margin:0 auto;display:flex;flex-wrap:wrap;gap:.75rem;align-items:center;justify-content:space-between}" +
    "#mtm-consent p{margin:0;flex:1 1 22rem}#mtm-consent a{color:#111827;text-decoration:underline}" +
    "#mtm-consent .b{display:flex;gap:.5rem;flex-wrap:wrap}#mtm-consent button{font:inherit;padding:.45rem 1rem;border-radius:4px;border:2px solid #111827;cursor:pointer;min-height:44px}" +
    "#mtm-consent .acc{background:#111827;color:#fff}#mtm-consent .rej{background:#fff;color:#111827}" +
    "#mtm-consent button:focus-visible{outline:3px solid #b91c1c;outline-offset:2px}" +
    ".consent-link{background:none;border:0;padding:0;font:inherit;color:inherit;text-decoration:underline;cursor:pointer}";
  function ensureStyle() {
    if (document.getElementById("mtm-consent-css")) return;
    var s = document.createElement("style");
    s.id = "mtm-consent-css";
    s.textContent = css;
    document.head.appendChild(s);
  }
  function close() {
    var el = document.getElementById("mtm-consent");
    if (el) el.parentNode.removeChild(el);
  }
  function choose(v) {
    save(v);
    if (v === "granted") loadGa();
    else {
      gtagSafe("consent", "update", {
        analytics_storage: "denied",
        ad_storage: "denied",
        ad_user_data: "denied",
        ad_personalization: "denied"
      });
      clearGaCookies();
    }
    close();
  }
  function show(focus) {
    ensureStyle();
    if (document.getElementById("mtm-consent")) return;
    var box = document.createElement("div");
    box.id = "mtm-consent";
    box.setAttribute("role", "region");
    box.setAttribute("aria-label", "Cookie choices");
    box.innerHTML =
      '<div class="in"><p>We use Google Analytics and Cloudflare Web Analytics only if you accept. ' +
      'Those scripts load only after Accept. Reject is equally available. ' +
      '<a href="/privacy/#google-analytics">Privacy Policy</a></p>' +
      '<div class="b"><button type="button" class="acc">Accept</button>' +
      '<button type="button" class="rej">Reject</button></div></div>';
    box.querySelector(".acc").addEventListener("click", function () { choose("granted"); });
    box.querySelector(".rej").addEventListener("click", function () { choose("denied"); });
    document.body.appendChild(box);
    if (focus) box.querySelector(".rej").focus();
  }
  document.addEventListener("click", function (e) {
    var t = e.target && e.target.closest ? e.target.closest("[data-consent-open]") : null;
    if (t) { e.preventDefault(); show(true); }
  });
  function init() {
    ensureStyle();
    if (gpcDenied()) {
      save("denied");
      gtagSafe("consent", "update", {
        analytics_storage: "denied",
        ad_storage: "denied",
        ad_user_data: "denied",
        ad_personalization: "denied"
      });
      return;
    }
    var v = read();
    if (v === "granted") loadGa();
    else if (v !== "denied") show(false);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
