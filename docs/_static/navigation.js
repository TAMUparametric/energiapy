// Native theme controls own search, appearance, and the mobile dialog.
const sectionToggle = document.querySelector(".ep-section-toggle");
const sectionDialog = document.getElementById("pst-primary-sidebar-modal");
const sectionClose = document.querySelector(".ep-sidebar-close");

if (sectionToggle && sectionDialog) {
  let sectionFocusTarget = null;
  sectionDialog.setAttribute("aria-label", sectionToggle.textContent.trim());
  new MutationObserver(() => {
    sectionToggle.setAttribute("aria-expanded", String(sectionDialog.open));
  }).observe(sectionDialog, { attributes: true, attributeFilter: ["open"] });

  sectionClose?.addEventListener("click", () => sectionDialog.close());
  sectionDialog.addEventListener("click", event => {
    const anchor = event.target.closest("a[href]");
    if (!anchor) return;
    const destination = new URL(anchor.href);
    if (destination.origin !== location.origin || destination.pathname !== location.pathname || destination.search !== location.search) return;
    const target = document.getElementById(decodeURIComponent(destination.hash.slice(1)))
      || document.getElementById("main-content");
    sectionFocusTarget = target.querySelector("h1, h2, h3, h4, h5, h6") || target;
    sectionFocusTarget.setAttribute("tabindex", "-1");
    sectionDialog.close();
  });
  sectionDialog.addEventListener("close", () => {
    const destination = sectionFocusTarget || sectionToggle;
    sectionFocusTarget = null;
    requestAnimationFrame(() => {
      if (destination.getClientRects().length) destination.focus({ preventScroll: true });
    });
  });
  window.matchMedia("(min-width: 992px)").addEventListener("change", event => {
    if (event.matches && sectionDialog.open) sectionDialog.close();
  });
}

const articleMenus = [...document.querySelectorAll(".ep-article-menu")];
articleMenus.forEach(menu => {
  menu.addEventListener("toggle", () => {
    if (menu.open) articleMenus.forEach(other => {
      if (other !== menu) other.open = false;
    });
  });
  menu.addEventListener("keydown", event => {
    if (event.key === "Escape" && menu.open) {
      event.preventDefault();
      event.stopPropagation();
      menu.open = false;
      menu.querySelector("summary").focus();
    }
  });
});
document.addEventListener("pointerdown", event => {
  articleMenus.forEach(menu => {
    if (!menu.contains(event.target)) menu.open = false;
  });
});

document.querySelector(".ep-page-outline")?.addEventListener("click", event => {
  const anchor = event.target.closest("a[href^='#']");
  if (!anchor) return;
  const target = document.getElementById(decodeURIComponent(anchor.hash.slice(1)));
  if (!target) return;
  event.currentTarget.open = false;
  target.setAttribute("tabindex", "-1");
  target.focus({ preventScroll: true });
});
