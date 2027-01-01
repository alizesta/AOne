import "../android.css";

// Android-only shell: the bottom navigation owns Chat, Library, Settings, Theme and Chats.
export function installAndroidShell(doc = document) {
  const root = doc.documentElement;
  root.classList.add("aone-android");
  /** @returns {HTMLElement[]} */
  const all = selector => /** @type {HTMLElement[]} */ ([...doc.querySelectorAll(selector)]);
  const prefButton = text => all(".aone-ui-prefs button").find(button => button.textContent?.trim() === text);

  const language = doc.createElement("label");
  language.className = "aone-setting-row aone-android-language";
  const name = doc.createElement("span");
  const select = doc.createElement("select");
  select.append(new Option("فارسی", "fa"), new Option("English", "en"));
  language.append(name, select);
  select.addEventListener("change", () => prefButton(select.value === "fa" ? "فارسی" : "English")?.click());

  let scaleReset = false;
  const sync = () => {
    if (!doc.querySelector(".aone-side")) return;
    // Text scaling is removed on Android; normalize migrated values once.
    const full = prefButton("100%");
    if (full && !scaleReset) { scaleReset = true; full.click(); }
    const panel = all(".aone-settings__panel").find(node =>
      ["Appearance", "ظاهر"].includes(node.querySelector("h2")?.textContent ?? ""));
    if (!panel) { language.remove(); return; }
    const list = panel.querySelector(".aone-settings__list");
    if (list && !panel.contains(language)) list.before(language);
    const title = root.lang === "fa" ? "زبان" : "Language";
    if (name.textContent !== title) name.textContent = title;
    if (select.value !== root.lang) select.value = root.lang;
  };
  const observer = new MutationObserver(sync);
  observer.observe(doc.body, { childList: true, subtree: true, characterData: true });
  observer.observe(root, { attributes: true, attributeFilter: ["lang"] });
  sync();

  // Android may resize either the layout viewport or only the visual viewport for IME.
  // Pin the app grid to the actually visible area so the composer and bottom tabs remain reachable.
  const view = doc.defaultView;
  const visual = view?.visualViewport;
  let widestViewport = 0;
  let viewportWidth = Number(view?.innerWidth || 0);
  const updateVisibleViewport = () => {
    const fallback = Number(view?.innerHeight || 0);
    const measured = Number(visual?.height || fallback);
    const height = Math.round(Math.max(200, Math.min(fallback || measured, measured)));
    const width = Number(view?.innerWidth || 0);
    if (width !== viewportWidth) {
      viewportWidth = width;
      widestViewport = Math.max(fallback, measured);
    } else {
      widestViewport = Math.max(widestViewport, fallback, measured);
    }
    if (height > 0) root.style.setProperty("--aone-android-visible-height", height + "px");
    const editing = Boolean(doc.activeElement?.matches("input, textarea, [contenteditable=true]"));
    root.classList.toggle("aone-keyboard-open", editing && widestViewport - height > 100);
  };
  updateVisibleViewport();
  view?.addEventListener("resize", updateVisibleViewport, { passive: true });
  visual?.addEventListener("resize", updateVisibleViewport, { passive: true });
  visual?.addEventListener("scroll", updateVisibleViewport, { passive: true });
  doc.addEventListener("focusin", updateVisibleViewport);
  doc.addEventListener("focusout", () => view?.setTimeout(updateVisibleViewport, 80));

  const TABS = ".aone-side > button:not(.aone-theme-toggle, .aone-mobile-chats)";
  const reduced = () => Boolean(doc.defaultView?.matchMedia?.("(prefers-reduced-motion: reduce)").matches);
  const page = () => /** @type {HTMLElement | null} */ (doc.querySelector(".aone-app .layout > :not(.aone-side)"));
  // A new page slides in from the side it lives on: tab taps, swipes and settings sections.
  const slide = offset => doc.defaultView?.requestAnimationFrame(() => {
    if (!reduced()) page()?.animate?.(
      [{ transform: `translateX(${offset}px)`, opacity: 0.3 }, { transform: "none", opacity: 1 }],
      { duration: 260, easing: "cubic-bezier(.2,.8,.2,1)" });
  });
  const tabIndex = () => all(TABS).findIndex(button => button.classList.contains("selected"));
  doc.addEventListener("click", event => {
    if (!(/** @type {Element | null} */ (event.target))?.closest(TABS)) return;
    const before = tabIndex();
    doc.defaultView?.requestAnimationFrame(() => {
      const after = tabIndex();
      if (after >= 0 && after !== before) slide(after > before ? 48 : -48);
    });
  }, true);
  let detail = root.classList.contains("aone-settings-detail");
  new MutationObserver(() => {
    const open = root.classList.contains("aone-settings-detail");
    if (open === detail) return;
    detail = open;
    slide((root.lang === "fa") === open ? -48 : 48);
  }).observe(root, { attributes: true, attributeFilter: ["class"] });

  let start = null;
  // The page follows the finger a little, then settles back or gives way to the next one.
  const release = () => {
    const node = page();
    const from = node?.style.translate;
    if (!node || !from) return;
    node.style.translate = "";
    if (!reduced()) node.animate?.([{ translate: from }, { translate: "0px" }], { duration: 180, easing: "ease-out" });
  };
  doc.addEventListener("touchmove", event => {
    const touch = event.touches?.[0];
    if (!start || !touch || root.classList.contains("aone-drawer")) return;
    const dx = touch.clientX - start.x;
    const dy = touch.clientY - start.y;
    const node = page();
    if (!node || (start.fromHistory && dx > 0) || Math.abs(dx) < 12 || Math.abs(dx) < 1.5 * Math.abs(dy)) return;
    const next = tabIndex() + (dx < 0 ? 1 : -1);
    const pull = next >= 0 && next < all(TABS).length ? 0.35 : 0.08;
    node.style.translate = Math.max(-72, Math.min(72, dx * pull)) + "px";
  }, { passive: true });
  const blocked = [
    "input", "textarea", "select", "button", "a", "pre", "table",
    "[role=tablist]", "[role=dialog]", "[role=button]", ".aone-glass-slider",
    ".aone-composer", ".aone-conversation-list",
    ".aone-settings__panel", ".aone-domain-panel", ".aone-emoji"
  ].join(",");
  doc.addEventListener("touchstart", event => {
    const target = /** @type {Element | null} */ (event.target);
    const touch = event.touches?.length === 1 ? event.touches[0] : null;
    // The open drawer is mostly buttons and the list, so a swipe on it or its scrim must still close it.
    if (root.classList.contains("aone-drawer") && !target?.closest("input, textarea")) {
      start = touch ? { x: touch.clientX, y: touch.clientY, fromHistory: false } : null;
      return;
    }
    // Settings rows are buttons, but a horizontal drag across them is still a page swipe.
    const settingsTabs = Boolean(target?.closest(".aone-settings > .aone-glass-tabs, .aone-android-section > .aone-settings-sidenav"));
    const inChatHistory = Boolean(target?.closest(".aone-message-viewport"));
    const blockedTarget = target?.closest(blocked);
    const allowed = !blockedTarget || settingsTabs;
    const historyEdge = !inChatHistory
      || (touch && touch.clientX < doc.defaultView.innerWidth * 0.18);
    start = touch && allowed && historyEdge
      ? { x: touch.clientX, y: touch.clientY, fromHistory: inChatHistory }
      : null;
  }, { passive: true });

  const finishSwipe = event => {
    release();
    if (!start) return;
    const origin = start;
    const touch = event.changedTouches?.[0];
    const from = origin.x;
    const dx = (touch?.clientX ?? from) - from;
    const dy = (touch?.clientY ?? origin.y) - origin.y;
    start = null;
    if (!touch || Math.abs(dx) < 60 || Math.abs(dx) < 2 * Math.abs(dy)) return;

    // Inside chat history, only an intentional left-edge gesture may open the Chats drawer.
    if (origin.fromHistory) {
      if (dx > 0 && from < doc.defaultView.innerWidth * 0.18
          && doc.querySelector(".aone-chat-workspace")) {
        root.classList.add("aone-drawer");
      }
      return;
    }

    if (root.classList.contains("aone-drawer")) {
      if (dx < 0) root.classList.remove("aone-drawer");
      return;
    }
    // A deliberate right swipe from the left screen edge opens the Chats drawer.
    if (dx > 0 && from < doc.defaultView.innerWidth * 0.18 && doc.querySelector(".aone-chat-workspace")) {
      root.classList.add("aone-drawer");
      return;
    }
    const step = dx < 0 ? 1 : -1;
    const settings = doc.querySelector(".aone-settings");
    if (settings) {
      const sections = all(".aone-settings > .aone-glass-tabs button").filter(button => button.offsetParent);
      const index = sections.findIndex(button => button.getAttribute("aria-selected") === "true");
      const next = sections[index + (settings.getAttribute("dir") === "rtl" ? -step : step)];
      if (next) { next.click(); next.scrollIntoView({ block: "nearest", inline: "nearest" }); return; }
    }
    const [chat, library, settingsPage] = all(TABS);
    const tabs = [chat, library, settingsPage];
    const current = tabs.findIndex(button => button?.classList.contains("selected"));
    if (current >= 0) tabs[current + step]?.click();
  };
  doc.addEventListener("touchend", finishSwipe, { passive: true });
  doc.addEventListener("touchcancel", () => { start = null; release(); }, { passive: true });
  doc.addEventListener("click", event => {
    const target = /** @type {Element | null} */ (event.target);
    if (target?.closest(".aone-conversation-select, .aone-rail-heading button")) root.classList.remove("aone-drawer");
  });
}
