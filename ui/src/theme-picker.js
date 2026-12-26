// Light, dark or follow Windows. Adds one row to the Appearance settings panel.
const KEY = "aone.ui.theme";
const MODES = [["auto", "خودکار (ویندوز)", "Automatic (Windows)"], ["light", "روشن", "Light"], ["dark", "تاریک", "Dark"]];

function stored() {
  try { return localStorage.getItem(KEY); } catch { return null; }
}

export function installThemePicker(doc = document) {
  let chosen = stored() ?? "auto";
  const apply = () => {
    if (chosen === "auto") delete doc.documentElement.dataset.aoneTheme;
    else doc.documentElement.dataset.aoneTheme = chosen;
  };
  const row = doc.createElement("label");
  row.className = "aone-setting-row aone-font-row";
  const name = doc.createElement("span");
  const select = doc.createElement("select");
  row.append(name, select);
  const paint = () => {
    const fa = doc.documentElement.lang === "fa";
    name.textContent = fa ? "پوسته" : "Theme";
    select.replaceChildren(...MODES.map(([id, faName, en]) => new Option(fa ? faName : en, id)));
    select.value = chosen;
  };
  select.addEventListener("change", () => {
    chosen = select.value;
    try { localStorage.setItem(KEY, chosen); } catch { /* lasts until the app closes */ }
    apply();
  });
  const attach = () => {
    const panel = [...doc.querySelectorAll(".aone-settings__panel")].find((node) =>
      ["Appearance", "ظاهر"].includes(node.querySelector("h2")?.textContent));
    if (!panel) { row.remove(); return; }
    if (panel.contains(row)) return;
    paint();
    panel.querySelector(".aone-settings__list")?.before(row);
  };
  new MutationObserver(attach).observe(doc.body, { childList: true, subtree: true, characterData: true });
  doc.defaultView?.addEventListener("storage", (event) => {
    if (event.key === KEY && event.newValue) { chosen = event.newValue; apply(); paint(); }
  });
  apply();
  attach();
}
