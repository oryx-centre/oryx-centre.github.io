(function () {
  document.documentElement.classList.add("js");
  var header = document.querySelector("header.site .nav-in");
  var nav = header && header.querySelector(".nav-links");
  var toggle = header && header.querySelector(".nav-toggle");
  var backdrop = document.querySelector(".nav-backdrop");
  var lastFocus = null;

  function isCompact() {
    return window.matchMedia("(max-width: 1150px)").matches;
  }

  function placeNav() {
    if (!header || !nav) return;
    if (isCompact()) {
      if (backdrop && backdrop.parentNode !== document.body) document.body.appendChild(backdrop);
      if (nav.parentNode !== document.body) document.body.appendChild(nav);
    } else if (nav.parentNode !== header) {
      var cta = header.querySelector(".btn");
      if (cta) header.insertBefore(nav, cta);
      else header.appendChild(nav);
    }
  }

  function focusables() {
    if (!nav) return [];
    return Array.prototype.slice.call(
      nav.querySelectorAll('a[href], button:not([disabled])')
    );
  }

  function setOpen(open) {
    if (!nav || !toggle) return;
    nav.classList.toggle("is-open", open);
    if (backdrop) backdrop.classList.toggle("is-open", open);
    document.body.classList.toggle("nav-open", open);
    toggle.setAttribute("aria-expanded", open ? "true" : "false");
    toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    toggle.textContent = open ? "Close" : "Menu";
    if (isCompact()) {
      nav.setAttribute("aria-hidden", open ? "false" : "true");
      if (open) {
        lastFocus = document.activeElement;
        var first = focusables()[0];
        if (first) first.focus();
      } else if (lastFocus && typeof lastFocus.focus === "function") {
        lastFocus.focus();
      } else {
        toggle.focus();
      }
    } else {
      nav.removeAttribute("aria-hidden");
    }
  }

  if (header && nav) {
    if (!nav.id) nav.id = "primary-nav";
    if (!toggle) {
      toggle = document.createElement("button");
      toggle.type = "button";
      toggle.className = "nav-toggle";
      toggle.setAttribute("aria-expanded", "false");
      toggle.setAttribute("aria-controls", nav.id);
      toggle.setAttribute("aria-label", "Open menu");
      toggle.textContent = "Menu";
      header.insertBefore(toggle, nav);
    }
    if (!backdrop) {
      backdrop = document.createElement("div");
      backdrop.className = "nav-backdrop";
      backdrop.setAttribute("aria-hidden", "true");
      document.body.appendChild(backdrop);
    }
    placeNav();

    toggle.addEventListener("click", function () {
      setOpen(!nav.classList.contains("is-open"));
    });
    backdrop.addEventListener("click", function () {
      setOpen(false);
    });
    nav.addEventListener("click", function (event) {
      if (event.target.closest("a") && isCompact()) setOpen(false);
    });
    document.addEventListener("keydown", function (event) {
      if (!nav.classList.contains("is-open")) return;
      if (event.key === "Escape") {
        event.preventDefault();
        setOpen(false);
        return;
      }
      if (event.key !== "Tab") return;
      var items = [toggle].concat(focusables());
      if (!items.length) return;
      var first = items[0];
      var last = items[items.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    });
    window.addEventListener("resize", function () {
      placeNav();
      if (!isCompact()) setOpen(false);
      else if (!nav.classList.contains("is-open")) nav.setAttribute("aria-hidden", "true");
    });
    if (isCompact()) nav.setAttribute("aria-hidden", "true");
  }

  if (!document.querySelector(".skip")) {
    var skip = document.createElement("a");
    skip.className = "skip";
    skip.href = document.getElementById("main") ? "#main" : "#content";
    skip.textContent = "Skip to content";
    document.body.insertBefore(skip, document.body.firstChild);
  }

  var main = document.querySelector("main");
  if (!main) {
    var content = document.getElementById("content");
    if (!content) {
      content = document.createElement("main");
      content.id = "main";
      var nodes = Array.prototype.slice.call(document.body.childNodes);
      nodes.forEach(function (node) {
        if (node.nodeType === 1) {
          var tag = node.tagName;
          if (tag === "HEADER" || tag === "FOOTER" || tag === "SCRIPT" || tag === "NAV") return;
          if (node.classList && (node.classList.contains("skip") || node.classList.contains("nav-backdrop") || node.classList.contains("progress"))) return;
        }
        content.appendChild(node);
      });
      var footer = document.querySelector("footer");
      if (footer) document.body.insertBefore(content, footer);
      else document.body.appendChild(content);
    }
  } else if (!main.id) {
    main.id = "main";
  }
  main = document.querySelector("main");
  if (main && !main.hasAttribute("tabindex")) main.setAttribute("tabindex", "-1");

  var path = (location.pathname.split("/").pop() || "index.html").toLowerCase();
  document.querySelectorAll(".nav-links a").forEach(function (link) {
    var href = (link.getAttribute("href") || "").split("#")[0].split("/").pop();
    if (href && href === path) link.setAttribute("aria-current", "page");
  });
})();
