(function () {
  "use strict";

  var prefersReduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var srStatus = document.getElementById("sr-status");

  if (!prefersReduced && "IntersectionObserver" in window) {
    document.documentElement.classList.add("js-motion");
  }

  function announce(message) {
    if (!srStatus) return;
    srStatus.textContent = "";
    window.setTimeout(function () {
      srStatus.textContent = message;
    }, 20);
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.left = "-9999px";
      document.body.appendChild(ta);
      ta.focus();
      ta.select();
      try {
        document.execCommand("copy");
        resolve();
      } catch (err) {
        reject(err);
      } finally {
        document.body.removeChild(ta);
      }
    });
  }

  function flashButton(btn, tempLabel, srMessage) {
    if (!btn) return;
    var labelTarget = btn.querySelector("[data-btn-label]") || btn;
    var original = labelTarget.getAttribute("data-original-label") || labelTarget.textContent;
    labelTarget.setAttribute("data-original-label", original);
    labelTarget.textContent = tempLabel;
    btn.setAttribute("data-copied", "true");
    if (srMessage) announce(srMessage);
    window.clearTimeout(btn._copyTimer);
    btn._copyTimer = window.setTimeout(function () {
      labelTarget.textContent = original;
      btn.removeAttribute("data-copied");
    }, 1800);
  }

  // 1. One-click email copy buttons
  document.querySelectorAll("[data-copy-email]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var email = btn.getAttribute("data-copy-email");
      copyText(email).then(function () {
        flashButton(btn, "Copied", "Email address copied to clipboard.");
      });
    });
  });

  // 2. ClearFare Crisp 2-State Toggle (Today's Drip Flow <-> ClearFare All-In)
  document.querySelectorAll("[data-cf-widget]").forEach(function (widget) {
    var btns = Array.prototype.slice.call(widget.querySelectorAll("[data-target]"));
    var panels = Array.prototype.slice.call(widget.querySelectorAll("[data-cf-panel]"));

    function setState(state) {
      widget.setAttribute("data-state", state);
      btns.forEach(function (b) {
        b.setAttribute("aria-pressed", b.getAttribute("data-target") === state ? "true" : "false");
      });
      panels.forEach(function (p) {
        p.hidden = p.getAttribute("data-cf-panel") !== state;
      });
    }

    btns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        setState(btn.getAttribute("data-target"));
      });
    });
  });

  // 3. Staggered Scroll Reveals
  var revealEls = Array.prototype.slice.call(document.querySelectorAll("[data-reveal]"));
  if (revealEls.length) {
    if (!prefersReduced && "IntersectionObserver" in window) {
      var revealObs = new IntersectionObserver(
        function (entries) {
          entries.forEach(function (entry) {
            if (entry.isIntersecting) {
              entry.target.classList.add("is-visible");
              revealObs.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.08, rootMargin: "0px 0px -24px 0px" }
      );
      revealEls.forEach(function (el) {
        revealObs.observe(el);
      });
      window.setTimeout(function () {
        revealEls.forEach(function (el) {
          if (el.getBoundingClientRect().top < window.innerHeight * 1.15) {
            el.classList.add("is-visible");
          }
        });
      }, 450);
    } else {
      revealEls.forEach(function (el) {
        el.classList.add("is-visible");
      });
    }
  }

  // 4. KPI Count-Up Animation on Dark Scale Strip
  var countEls = Array.prototype.slice.call(document.querySelectorAll("[data-count-to]"));
  if (countEls.length && !prefersReduced) {
    var runCount = function (el) {
      var from = parseFloat(el.getAttribute("data-count-from") || "0");
      var to = parseFloat(el.getAttribute("data-count-to") || "0");
      var prefix = el.getAttribute("data-count-prefix") || "";
      var suffix = el.getAttribute("data-count-suffix") || "";
      var useComma = el.getAttribute("data-count-comma") === "true";
      var duration = 820;
      var start = performance.now();

      var step = function (now) {
        var t = Math.min(1, (now - start) / duration);
        var eased = 1 - Math.pow(1 - t, 3);
        var current = Math.round(from + (to - from) * eased);
        var formatted = useComma ? current.toLocaleString("en-US") : String(current);
        el.textContent = prefix + formatted + suffix;
        if (t < 1) window.requestAnimationFrame(step);
      };
      window.requestAnimationFrame(step);
    };

    var impactBand = document.getElementById("impact-strip");
    if (impactBand && "IntersectionObserver" in window) {
      var started = false;
      var countObs = new IntersectionObserver(
        function (entries) {
          if (entries[0].isIntersecting && !started) {
            started = true;
            countEls.forEach(runCount);
            countObs.disconnect();
          }
        },
        { threshold: 0.2 }
      );
      countObs.observe(impactBand);
    } else {
      countEls.forEach(runCount);
    }
  }

  // 5. Case Study Sticky Reading Progress Bar
  var progressBar = document.getElementById("reading-progress");
  if (progressBar) {
    var ticking = false;
    var updateProgress = function () {
      var scrollTop = window.scrollY || document.documentElement.scrollTop;
      var docHeight = document.documentElement.scrollHeight - window.innerHeight;
      var pct = docHeight > 0 ? Math.min(100, Math.max(0, (scrollTop / docHeight) * 100)) : 0;
      progressBar.style.width = pct.toFixed(1) + "%";
      ticking = false;
    };
    window.addEventListener("scroll", function () {
      if (!ticking) {
        window.requestAnimationFrame(updateProgress);
        ticking = true;
      }
    }, { passive: true });
    updateProgress();
  }

  // 6. Accessible Topic-Lens Tablist with Gliding Pill + FLIP Card Reorder
  var sectionsRoot = document.getElementById("sections-root");
  var tablist = document.getElementById("lens-tablist");
  if (!sectionsRoot || !tablist) return;

  var tabs = Array.prototype.slice.call(tablist.querySelectorAll('[role="tab"]'));
  var sliderPill = document.getElementById("lens-slider-pill");
  var flagshipGrid = document.getElementById("flagship-grid");
  var enterpriseGrid = document.getElementById("enterprise-grid");
  var professionalSection = document.getElementById("professional");
  var projectsSection = document.getElementById("projects");
  var lensCaption = document.getElementById("lens-caption");
  var shareBtn = document.getElementById("share-view-btn");

  var validViews = {};
  tabs.forEach(function (tab) {
    validViews[tab.getAttribute("data-lens")] = tab.getAttribute("data-caption") || "";
  });

  function positionSliderPill(activeTab) {
    if (!sliderPill || !activeTab) return;
    sliderPill.style.width = activeTab.offsetWidth + "px";
    sliderPill.style.transform = "translateX(" + activeTab.offsetLeft + "px)";
    sliderPill.classList.add("is-ready");
  }

  function reorderWithFlip(container, view, animate) {
    if (!container) return;
    var items = Array.prototype.slice.call(container.children);
    var firstRects = new Map();
    if (animate && !prefersReduced) {
      items.forEach(function (el) {
        firstRects.set(el, el.getBoundingClientRect());
      });
    }

    items.sort(function (a, b) {
      var orderA = parseInt(a.getAttribute("data-order-" + view) || "99", 10);
      var orderB = parseInt(b.getAttribute("data-order-" + view) || "99", 10);
      return orderA - orderB;
    });
    items.forEach(function (el) {
      container.appendChild(el);
    });

    if (animate && !prefersReduced) {
      items.forEach(function (el) {
        var first = firstRects.get(el);
        var last = el.getBoundingClientRect();
        if (!first) return;
        var dx = first.left - last.left;
        var dy = first.top - last.top;
        if (Math.abs(dx) > 1 || Math.abs(dy) > 1) {
          el.style.transition = "none";
          el.style.transform = "translate(" + dx + "px, " + dy + "px)";
          void el.offsetWidth;
          el.style.transition = "transform 0.44s cubic-bezier(0.22, 1, 0.36, 1)";
          el.style.transform = "";
          window.setTimeout(function () {
            el.style.transition = "";
          }, 460);
        }
      });
    }
  }

  function applyView(view, updateUrl, moveFocus, animateFlip) {
    var normalized = Object.prototype.hasOwnProperty.call(validViews, view) ? view : "all";
    var activeTabEl = null;

    tabs.forEach(function (tab) {
      var isActive = tab.getAttribute("data-lens") === normalized;
      tab.setAttribute("aria-selected", isActive ? "true" : "false");
      tab.setAttribute("tabindex", isActive ? "0" : "-1");
      if (isActive) {
        activeTabEl = tab;
        if (moveFocus) tab.focus();
      }
    });

    positionSliderPill(activeTabEl);

    if (lensCaption) {
      lensCaption.textContent = validViews[normalized];
      lensCaption.hidden = normalized === "all";
    }

    reorderWithFlip(flagshipGrid, normalized, animateFlip);
    reorderWithFlip(enterpriseGrid, normalized, animateFlip);

    if (professionalSection && projectsSection) {
      if (normalized === "product" || normalized === "strategy") {
        sectionsRoot.insertBefore(projectsSection, professionalSection);
      } else {
        sectionsRoot.insertBefore(professionalSection, projectsSection);
      }
    }

    if (updateUrl && window.history && window.history.replaceState) {
      var url = new URL(window.location.href);
      if (normalized === "all") {
        url.searchParams.delete("view");
      } else {
        url.searchParams.set("view", normalized);
      }
      window.history.replaceState({}, "", url.toString());
    }
  }

  tabs.forEach(function (tab, index) {
    tab.addEventListener("click", function () {
      applyView(tab.getAttribute("data-lens"), true, false, true);
    });

    tab.addEventListener("keydown", function (event) {
      var nextIndex = null;
      if (event.key === "ArrowRight") {
        nextIndex = (index + 1) % tabs.length;
      } else if (event.key === "ArrowLeft") {
        nextIndex = (index - 1 + tabs.length) % tabs.length;
      } else if (event.key === "Home") {
        nextIndex = 0;
      } else if (event.key === "End") {
        nextIndex = tabs.length - 1;
      }
      if (nextIndex !== null) {
        event.preventDefault();
        applyView(tabs[nextIndex].getAttribute("data-lens"), true, true, true);
      }
    });
  });

  if (shareBtn) {
    shareBtn.addEventListener("click", function () {
      copyText(window.location.href).then(function () {
        flashButton(shareBtn, "Link copied", "Current view link copied to clipboard.");
      });
    });
  }

  var initialParams = new URLSearchParams(window.location.search);
  applyView(initialParams.get("view") || "all", false, false, false);

  var syncPillNow = function () {
    positionSliderPill(tablist.querySelector('[aria-selected="true"]'));
  };
  window.addEventListener("resize", syncPillNow);
  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(syncPillNow);
  }
})();