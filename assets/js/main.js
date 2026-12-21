/* ==========================================================================
   CASPA — sito di cybersecurity — interazioni e bilinguismo IT / EN
   ========================================================================== */

(function () {
  "use strict";

  var html = document.documentElement;
  var STORAGE_KEY = "sito-cyber-lang";
  var config = window.SITE_CONFIG || {};
  var dict = (window.SITE_I18N && window.SITE_I18N.en) || {};

  /* ---------- Configurazione: email ---------- */

  if (config.email) {
    document.querySelectorAll("[data-email]").forEach(function (el) {
      el.textContent = config.email;
    });
    document.querySelectorAll("[data-email-link]").forEach(function (el) {
      el.setAttribute("href", "mailto:" + config.email);
    });
  }

  function lastPathSegment(url) {
    return String(url).replace(/\/+$/, "").split("/").pop();
  }

  if (config.github) {
    document.querySelectorAll("[data-config-link=\"github\"]").forEach(function (el) {
      el.setAttribute("href", config.github);
    });
    document.querySelectorAll("[data-config-text=\"github\"]").forEach(function (el) {
      el.textContent = "@" + lastPathSegment(config.github);
    });
  }

  if (config.linkedin) {
    document.querySelectorAll("[data-config-link=\"linkedin\"]").forEach(function (el) {
      el.setAttribute("href", config.linkedin);
    });
    document.querySelectorAll("[data-config-text=\"linkedin\"]").forEach(function (el) {
      el.textContent = "/in/" + lastPathSegment(config.linkedin);
    });
  }

  /* ---------- Bilinguismo ---------- */

  var textNodes = Array.prototype.slice.call(document.querySelectorAll("[data-i18n]"));
  var attrNodes = Array.prototype.slice.call(document.querySelectorAll("[data-i18n-attr]"));

  var originals = new Map();
  textNodes.forEach(function (el) {
    originals.set(el, el.innerHTML);
  });

  var attrOriginals = [];
  attrNodes.forEach(function (el) {
    el.getAttribute("data-i18n-attr").split(";").forEach(function (spec) {
      var parts = spec.split(":");
      var attr = parts.shift().trim();
      var key = parts.join(":").trim();
      if (attr && key) {
        attrOriginals.push({
          el: el,
          attr: attr,
          key: key,
          original: el.getAttribute(attr) || ""
        });
      }
    });
  });

  function applyLang(lang) {
    var isEn = lang === "en";

    textNodes.forEach(function (el) {
      var key = el.getAttribute("data-i18n");
      if (isEn && Object.prototype.hasOwnProperty.call(dict, key)) {
        el.innerHTML = dict[key];
      } else {
        el.innerHTML = originals.get(el);
      }
    });

    attrOriginals.forEach(function (item) {
      if (isEn && Object.prototype.hasOwnProperty.call(dict, item.key)) {
        item.el.setAttribute(item.attr, dict[item.key]);
      } else {
        item.el.setAttribute(item.attr, item.original);
      }
    });

    document.querySelectorAll(".lang-btn").forEach(function (btn) {
      var active = btn.getAttribute("data-lang") === lang;
      btn.setAttribute("aria-pressed", active ? "true" : "false");
    });

    html.setAttribute("lang", isEn ? "en" : "it");

    /* Se la finestra di dettaglio è aperta, si chiude: il contenuto va rigenerato nella nuova lingua */
    var openSlotDialog = document.getElementById("slotDialog");
    if (openSlotDialog && openSlotDialog.open && typeof openSlotDialog.close === "function") {
      openSlotDialog.close();
    }

    try {
      localStorage.setItem(STORAGE_KEY, lang);
    } catch (e) {
      /* Archiviazione non disponibile: la lingua vale per la pagina corrente. */
    }
  }

  var initialLang = null;
  try {
    initialLang = new URLSearchParams(window.location.search).get("lang");
  } catch (e) {
    initialLang = null;
  }
  if (initialLang !== "it" && initialLang !== "en") {
    try {
      initialLang = localStorage.getItem(STORAGE_KEY);
    } catch (e) {
      initialLang = null;
    }
  }
  if (initialLang !== "it" && initialLang !== "en") {
    initialLang = "it";
  }
  applyLang(initialLang);

  document.querySelectorAll(".lang-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      applyLang(btn.getAttribute("data-lang"));
    });
  });

  /* ---------- Testata: menu mobile e ombra allo scroll ---------- */

  var header = document.getElementById("siteHeader");
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("primaryNav");

  function closeNav() {
    if (!nav || !toggle) { return; }
    nav.classList.remove("is-open");
    toggle.setAttribute("aria-expanded", "false");
  }

  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });

    nav.addEventListener("click", function (event) {
      if (event.target.closest("a")) { closeNav(); }
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && nav.classList.contains("is-open")) {
        closeNav();
        toggle.focus();
      }
    });

    window.addEventListener("resize", function () {
      if (window.innerWidth > 960) { closeNav(); }
    });
  }

  function onScroll() {
    if (header) {
      header.classList.toggle("is-scrolled", window.scrollY > 8);
    }
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ---------- Comparsa progressiva degli elementi ---------- */

  var revealEls = Array.prototype.slice.call(document.querySelectorAll("[data-reveal]"));
  var reduceMotion = window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  if (!reduceMotion && "IntersectionObserver" in window) {
    html.classList.add("js");
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: "0px 0px -6% 0px", threshold: 0.04 });

    revealEls.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add("is-visible"); });
  }

  /* ---------- Filtro progetti ---------- */

  var filterBtns = Array.prototype.slice.call(document.querySelectorAll("[data-filter]"));
  var projectCards = Array.prototype.slice.call(document.querySelectorAll("[data-category]"));

  if (filterBtns.length && projectCards.length) {
    filterBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var filter = btn.getAttribute("data-filter");

        filterBtns.forEach(function (b) {
          b.setAttribute("aria-pressed", b === btn ? "true" : "false");
        });

        projectCards.forEach(function (card) {
          var show = filter === "all" || card.getAttribute("data-category") === filter;
          card.hidden = !show;
          if (show) {
            card.classList.add("is-visible");
          }
        });
      });
    });
  }

  /* Finestre del profilo: la finestra di dettaglio mostra lo stesso contenuto della scheda cliccata */
  var slotButtons = document.querySelectorAll("[data-slot]");
  var slotDialog = document.getElementById("slotDialog");

  if (slotButtons.length && slotDialog) {
    var slotDialogTitle = document.getElementById("slotDialogTitle");
    var slotDialogNum = document.getElementById("slotDialogNum");
    var slotDialogBody = document.getElementById("slotDialogBody");
    var slotClose = slotDialog.querySelector(".slot-close");

    slotButtons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var title = btn.querySelector(".card-title");
        var num = btn.querySelector(".card-num");
        var body = btn.querySelector(".slot-body");
        if (slotDialogTitle && title) slotDialogTitle.textContent = title.textContent;
        if (slotDialogNum && num) slotDialogNum.textContent = num.textContent;
        if (slotDialogBody && body) slotDialogBody.innerHTML = body.innerHTML;
        if (typeof slotDialog.showModal === "function") {
          slotDialog.showModal();
        } else {
          slotDialog.setAttribute("open", "");
        }
      });
    });

    if (slotClose) {
      slotClose.addEventListener("click", function () {
        if (typeof slotDialog.close === "function") slotDialog.close();
        else slotDialog.removeAttribute("open");
      });
    }

    slotDialog.addEventListener("click", function (event) {
      if (event.target === slotDialog) {
        if (typeof slotDialog.close === "function") slotDialog.close();
        else slotDialog.removeAttribute("open");
      }
    });
  }
})();
