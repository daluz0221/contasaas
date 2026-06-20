(function () {
  function initCarousel(options) {
    var root = document.querySelector(options.root);
    if (!root) return;

    var track = root.querySelector(options.track);
    var prev = root.querySelector(options.prev);
    var next = root.querySelector(options.next);
    var dots = root.querySelectorAll(options.dotSelector);
    if (!track || !prev || !next || dots.length === 0) return;

    var total = dots.length;
    var index = 0;

    function go(i) {
      index = options.clamp ? Math.max(0, Math.min(i, total - 1)) : ((i % total) + total) % total;
      track.style.transform = "translateX(-" + index * options.step + "%)";

      dots.forEach(function (dot, dotIndex) {
        var on = dotIndex === index;
        dot.setAttribute("aria-current", on ? "true" : "false");
        dot.className = options.dotClass + " h-2.5 rounded-full transition " + (on ? "w-8 bg-primary" : "w-2.5 bg-slate-300 hover:bg-slate-400");
      });

      if (options.clamp) {
        var hidePrev = index === 0;
        var hideNext = index === total - 1;
        prev.classList.toggle("invisible", hidePrev);
        prev.classList.toggle("pointer-events-none", hidePrev);
        prev.setAttribute("aria-hidden", hidePrev ? "true" : "false");
        next.classList.toggle("invisible", hideNext);
        next.classList.toggle("pointer-events-none", hideNext);
        next.setAttribute("aria-hidden", hideNext ? "true" : "false");
      }
    }

    prev.addEventListener("click", function () {
      go(index - 1);
    });
    next.addEventListener("click", function () {
      go(index + 1);
    });
    dots.forEach(function (dot) {
      dot.addEventListener("click", function () {
        go(Number(dot.getAttribute("data-index") || 0));
      });
    });
    go(0);
  }

  initCarousel({
    root: "[data-testimonial-carousel]",
    track: "#testimonial-track",
    prev: ".testimonial-prev",
    next: ".testimonial-next",
    dotSelector: ".testimonial-dot",
    dotClass: "testimonial-dot",
    step: 50,
    clamp: false,
  });

  initCarousel({
    root: "[data-onboarding-carousel]",
    track: "#onboarding-track",
    prev: ".onboarding-prev",
    next: ".onboarding-next",
    dotSelector: ".onboarding-dot",
    dotClass: "onboarding-dot",
    step: 25,
    clamp: true,
  });

  var filterButtons = document.querySelectorAll(".service-filter");
  var cards = document.querySelectorAll(".service-card");

  function applyFilter(filter) {
    filterButtons.forEach(function (button) {
      var isActive = button.dataset.filter === filter;
      button.setAttribute("aria-pressed", isActive ? "true" : "false");
      button.classList.toggle("is-active", isActive);
      button.classList.toggle("bg-[#001F5C]", isActive);
      button.classList.toggle("text-white", isActive);
      button.classList.toggle("border-primary", isActive);
      button.classList.toggle("bg-[#EEF1F6]", !isActive);
      button.classList.toggle("text-[#3D4657]", !isActive);
      button.classList.toggle("border-[#D2D8E2]", !isActive);
    });

    cards.forEach(function (card) {
      var audience = card.dataset.audience || "";
      var shouldShow = filter === "all" || audience.split(" ").includes(filter);
      card.style.display = shouldShow ? "" : "none";
    });
  }

  filterButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      applyFilter(button.dataset.filter || "all");
    });
  });

  var form = document.getElementById("contact-form");
  if (form) {
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var status = document.getElementById("contact-form-status");
      if (status) {
        status.textContent = "Gracias. El envio desde la web se activara proximamente; por ahora puede escribirnos por WhatsApp o al correo indicado.";
        status.classList.remove("hidden");
      }
    });
  }
})();
