import re,colorsys,pathlib,sys
root=pathlib.Path("ui")
files=[p for d in ("src","packages") for p in (root/d).rglob("*.css") if "node_modules" not in p.parts and p.name!="liquid.css"]
COL=re.compile(r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})(?![\w-])|rgba?\(\s*[\d.]+[\s,]+[\d.]+[\s,]+[\d.]+(?:\s*[,/]\s*[\d.]+%?)?\s*\)|(?<![\w#.-])(?:white|black)(?![\w(-])")
def parse(c):
    if c=="white": return 255,255,255,1.0
    if c=="black": return 0,0,0,1.0
    if c[0]=="#":
        h=c[1:]
        if len(h)<5: h="".join(x*2 for x in h)
        return int(h[0:2],16),int(h[2:4],16),int(h[4:6],16),(int(h[6:8],16)/255 if len(h)==8 else 1.0)
    n=re.findall(r"[\d.]+%?",c[c.index("(")+1:])
    a=1.0
    if len(n)>3: a=float(n[3][:-1])/100 if n[3].endswith("%") else float(n[3])
    return float(n[0]),float(n[1]),float(n[2]),a
def out(h,l,s,a):
    r,g,b=(round(x*255) for x in colorsys.hls_to_rgb(h,l,s))
    return f"#{r:02x}{g:02x}{b:02x}" if a>=1 else f"rgba({r},{g},{b},{round(a,3)})"
WINE=345/360
def dark(c,prop):
    r,g,b,a=parse(c)
    h,l,s=colorsys.rgb_to_hls(r/255,g/255,b/255)
    chroma=(max(r,g,b)-min(r,g,b))/255
    if "shadow" in prop:
        if l<.4: return out(0,0,0,min(.65,a*4))
        if chroma<.08 and l>.9: return out(0,1,0,min(a,.08))
    if 20<=h*360<=75 and chroma>.22 and l<.82:          # gold -> crimson
        return out(WINE,.70 if l<.40 else .47 if l<.62 else .56,.62,a)
    if chroma>.3 and not 20<=h*360<=75: return out(h,max(l,.62) if l<.5 else l,s,a)  # status colours
    if l>.8:  return out(WINE,.035+(l-.8)*.4,.14 if chroma<.15 else .30,a)          # surfaces
    if l<.3:  return out(WINE,.93-l*.3,.12,a)                                       # text
    return out(WINE,max(.28,min(.72,1-l)),.12,a)
DECL=re.compile(r"(?<=[{;])(\s*)([-\w]+)(\s*:)([^;{}]+)")
def decl(m):
    prop,val=m[2],m[4]
    if "light-dark(" in val or "url(" in val or prop in("content","color-scheme","mask","mask-image","-webkit-mask","-webkit-mask-image"): return m[0]
    def rep(x):
        c=x[0]
        d=dark(c,prop)
        return c if d==c else f"light-dark({c},{d})"
    parts=re.split(r"(\"[^\"]*\"|'[^']*')",val)
    parts[::2]=[COL.sub(rep,p) for p in parts[::2]]
    return m[1]+prop+m[3]+"".join(parts)
for p in files:
    t=p.read_text()
    n=DECL.sub(decl,t).replace("color-scheme: light;","color-scheme: light dark;").replace("color-scheme:light;","color-scheme:light dark;").replace("color-scheme:light}","color-scheme:light dark}")
    if n!=t: p.write_text(n); print(p)
(root/"src/liquid.css").write_text('''/* Liquid glass: white and gold by day, black and crimson by night. Imported last. */
:root{color-scheme:light dark}
:root[data-aone-theme="light"]{color-scheme:light}
:root[data-aone-theme="dark"]{color-scheme:dark}
html,body{background:light-dark(#f4f3f8,#050406)}
:root:not([data-aone-contrast="high"]) .aone-app,
:root:not([data-aone-contrast="high"]) .aone-app[data-aone-character]{
  --th-bg:light-dark(#f4f3f8,#050406);
  --th-panel:light-dark(rgba(255,255,255,.46),rgba(18,12,15,.55));
  --th-raised:light-dark(rgba(255,255,255,.66),rgba(44,30,38,.6));
  --th-line:light-dark(rgba(176,140,55,.30),rgba(190,48,82,.34));
  --th-text:light-dark(#1f1d1a,#f3ecee);
  --th-muted:light-dark(#6c675c,#a8969c);
  --th-neon:light-dark(#a8842c,#b32647);
  --th-ink:#fff;
  --th-glow:light-dark(rgba(190,150,55,.30),rgba(179,38,71,.42));
  --aone-accent:var(--th-neon)!important;--aone-accent-strong:light-dark(#8a6a1d,#e0607d)!important;
  --aone-accent-soft:light-dark(#7a5a10,#e8899e)!important;--aone-glow:var(--th-glow)!important;
  --violet:var(--th-neon);--cyan:var(--th-neon);--aone-neon-blue:var(--th-neon);
  --aone-neon-pink:var(--aone-accent-strong);--aone-neon-ink:var(--th-ink);
  background:
    radial-gradient(circle at 92% 6%,light-dark(rgba(255,214,130,.55),rgba(140,18,50,.34)),transparent 40%),
    radial-gradient(circle at 4% 45%,light-dark(rgba(182,208,255,.50),rgba(70,8,30,.32)),transparent 45%),
    radial-gradient(circle at 70% 100%,light-dark(rgba(255,204,190,.45),rgba(120,14,44,.24)),transparent 45%),
    var(--th-bg)!important;
}
.aone-app .backdrop .orb,.aone-app .backdrop .grid{display:none}
.aone-app .aone-settings-wrap{background:transparent!important}
.aone-app .layout .glass-surface,
.aone-app .aone-settings .aone-settings__list,
.aone-app .layout .aone-composer,
.aone-app .layout .aone-chat-main .aone-message__bubble{
  -webkit-backdrop-filter:blur(20px) saturate(1.7);backdrop-filter:blur(20px) saturate(1.7);
}
:root:not([data-aone-contrast="high"]) .aone-app .layout .glass-surface{
  border:1px solid light-dark(rgba(255,255,255,.8),rgba(255,255,255,.09))!important;border-radius:22px;
  box-shadow:0 10px 30px light-dark(rgba(80,70,40,.12),rgba(0,0,0,.45)),inset 0 1.5px 1px light-dark(#fff,rgba(255,255,255,.12))!important;
}
:root:not([data-aone-contrast="high"]) .aone-app .layout .aone-composer{border-radius:26px}
:root:not([data-aone-contrast="high"]) .aone-app .layout .aone-chat-main .aone-message__bubble{border-radius:20px}
:root:not([data-aone-contrast="high"]) .aone-app :is(.nav.aone-side>button.selected,.aone-glass-button--accent,.aone-glass-tabs button[aria-selected="true"],.aone-glass-segmented button[aria-pressed="true"],.aone-send-button:not(.is-stop):not(:disabled)),
:root:not([data-aone-contrast="high"]) .aone-app :is(.nav.aone-side>button.selected,.aone-glass-button--accent) *{color:#fff!important}
:root:not([data-aone-contrast="high"]) .aone-app .nav.aone-side>button.selected{background:var(--th-neon)!important;border-color:var(--th-neon)!important;border-radius:999px}
:root:not([data-aone-contrast="high"]) .aone-app :is(.aone-side-brand strong,.aone-side-brand strong *,.nav.aone-side>button:not(.selected) .aone-icon){color:var(--aone-accent-strong)!important}
:root:not([data-aone-contrast="high"]) .aone-app :is(.aone-settings,.aone-help) :is(h2,h3,h4,p[role="status"]){color:var(--aone-accent-soft)}
''')
(root/"src/theme-picker.js").write_text('''// Light, dark or follow Windows. Adds one row to the Appearance settings panel.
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
''')
m=root/"src/main.jsx"; t=m.read_text()
t=t.replace('import "./neon-lilac.css";','import "./neon-lilac.css";\nimport "./liquid.css";\nimport { installThemePicker } from "./theme-picker.js";')
t=t.replace("installFontPicker(import.meta","installThemePicker();\ninstallFontPicker(import.meta");m.write_text(t)
r=root/"src/chat/ConversationRail.jsx";t=r.read_text()
t=t.replace('background: "rgba(20,16,40,0.98)", border: "1px solid rgba(255,255,255,0.12)"','background: "light-dark(rgba(255,255,255,0.98),rgba(24,16,20,0.98))", border: "1px solid var(--th-line)"');r.write_text(t)
v=root/"vite.config.js";t=v.read_text().replace('target: "chrome120",','target: "chrome123",');v.write_text(t)
