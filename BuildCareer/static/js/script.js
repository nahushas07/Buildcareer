document.addEventListener("DOMContentLoaded", function () {
  // Mobile navigation drawer toggle
  const mobileToggle = document.getElementById("mobile-menu-toggle");
  const mobileDrawer = document.getElementById("mobile-drawer");
  if (mobileToggle && mobileDrawer) {
    mobileToggle.addEventListener("click", function () {
      const isOpen = mobileDrawer.classList.toggle("open");
      mobileToggle.setAttribute("aria-expanded", String(isOpen));
    });
  }

  // Register dropdown toggle
  const dropdownTriggers = document.querySelectorAll("[data-dropdown-toggle]");
  dropdownTriggers.forEach(function (trigger) {
    const targetId = trigger.getAttribute("data-dropdown-toggle");
    const menu = document.getElementById(targetId);
    if (!menu) return;

    trigger.addEventListener("click", function (event) {
      event.stopPropagation();
      const open = menu.classList.toggle("open");
      trigger.setAttribute("aria-expanded", String(open));
    });
  });

  document.addEventListener("click", function () {
    document.querySelectorAll(".dropdown-menu.open").forEach(function (menu) {
      menu.classList.remove("open");
    });
  });

  // Dismissible flash alerts
  document.querySelectorAll(".alert-close").forEach(function (btn) {
    btn.addEventListener("click", function () {
      const alertBox = btn.closest(".alert");
      if (alertBox) {
        alertBox.remove();
      }
    });
  });

  // Confirmation prompt before destructive actions (withdraw, delete, deactivate)
  document.querySelectorAll("[data-confirm]").forEach(function (el) {
    el.addEventListener("click", function (event) {
      const message = el.getAttribute("data-confirm");
      if (message && !window.confirm(message)) {
        event.preventDefault();
      }
    });
  });

  // Client-side PDF file validation (extension + max 5 MB)
  document.querySelectorAll('input[type="file"][data-pdf-only]').forEach(function (input) {
    input.addEventListener("change", function () {
      const file = input.files && input.files[0];
      const feedbackEl = document.getElementById(input.getAttribute("data-feedback-id") || "");
      if (!file) {
        if (feedbackEl) feedbackEl.textContent = "";
        return;
      }

      const maxSizeBytes = 5 * 1024 * 1024;
      const isPdf = file.name.toLowerCase().endsWith(".pdf");
      if (!isPdf) {
        if (feedbackEl) {
          feedbackEl.textContent = "Only PDF (.pdf) files are accepted.";
          feedbackEl.style.color = "#b91c1c";
        }
        input.value = "";
        return;
      }

      if (file.size > maxSizeBytes) {
        if (feedbackEl) {
          feedbackEl.textContent = "File size must not exceed 5 MB.";
          feedbackEl.style.color = "#b91c1c";
        }
        input.value = "";
        return;
      }

      if (feedbackEl) {
        const kb = Math.round(file.size / 1024);
        feedbackEl.textContent = `Selected: ${file.name} (${kb} KB)`;
        feedbackEl.style.color = "#15803d";
      }
    });
  });

  // Form submit button loading state
  document.querySelectorAll("form[data-loading-submit]").forEach(function (form) {
    form.addEventListener("submit", function () {
      const submitBtn = form.querySelector('button[type="submit"]');
      if (submitBtn && !submitBtn.disabled) {
        const loadingLabel = submitBtn.getAttribute("data-loading-text") || "Submitting...";
        submitBtn.dataset.originalText = submitBtn.textContent;
        submitBtn.textContent = loadingLabel;
        submitBtn.disabled = true;
      }
    });
  });
});
