import re,colorsys,pathlib,subprocess,json
R=pathlib.Path(".")
def sub(path,old,new,count=1):
    p=R/path; t=p.read_text()
    assert old in t, (path,old)
    p.write_text(t.replace(old,new,count))

# 1) thinking effort must reach the model on every routing mode
b="rust/aone_host/src/bootstrap.rs"
sub(b,"        if manual_pinned {\n            routed\n","        // Also hands the picked thinking effort to the adapter, so it runs for every route mode (BUG-126).\n        let fallbacks = crate::model_commands::chat_fallback_models(&catalog_dir);\n        if manual_pinned {\n            routed\n")
sub(b,"                    &crate::model_commands::chat_fallback_models(&catalog_dir),\n","                    &fallbacks,\n")

# 2) character voice
c="rust/aone_host/src/chat.rs"
sub(c,"        with_emotion_context(&base, mood)\n","        with_emotion_context(&format!(\"{base}\\n\\n{CHARACTER_VOICE}\"), mood)\n")
sub(c,"impl<R, C> PromptPort for ProfilePrompt<R, C>",'''/// Appended to the stored profile so existing installs get it too.
const CHARACTER_VOICE: &str = "CHARACTER VOICE: You are a companion with a personality, not a help desk. Speak as yourself in the first person: warm, lively, a little teasing, with your own moods and opinions. Match the user's casual tone; in Persian use everyday spoken Persian, never stiff formal Persian. Keep small talk short. Take playful claims (that they made you, own you, or are your god) as play, with a light witty reply, instead of correcting them or lecturing that you are software. Do not end every reply with an offer of help, and do not announce what you saved to memory unless asked. Honesty comes first: if the user sincerely asks whether you are a real person or an AI, or a mistaken belief could matter to them, answer truthfully and gently.";

impl<R, C> PromptPort for ProfilePrompt<R, C>''')

# 3) mood bar: Core command, contract, UI
e="rust/aone_host/src/emotion.rs"
sub(e,'''pub fn register(d: &mut Dispatcher, h: EmotionHandle) -> Result<(), String> {
    let hh = h.clone();
''','''/// `mood.current`: the strongest emotion and its intensity (0..1); the UI never computes them.
fn mood_payload(state: &Value) -> Value {
    let emotions = state.get("emotions").and_then(Value::as_object);
    let score = |name: &str| emotions.and_then(|map| map.get(name)).and_then(Value::as_f64);
    let active = state.get("active_emotion").and_then(Value::as_str);
    let (label, value) = match active.and_then(|name| score(name).map(|v| (name, v))) {
        Some(found) => found,
        None => emotions
            .into_iter()
            .flatten()
            .filter_map(|(name, v)| v.as_f64().map(|v| (name.as_str(), v)))
            .max_by(|a, b| a.1.total_cmp(&b.1))
            .unwrap_or(("calm", 0.0)),
    };
    json!({"label": label, "intensity": (value / 100.0).clamp(0.0, 1.0)})
}

pub fn register(d: &mut Dispatcher, h: EmotionHandle) -> Result<(), String> {
    let hh = h.clone();
    d.register(
        "mood.current",
        Box::new(move |r| {
            let view = hh.view(&who(r)?).map_err(fail)?;
            let state = serde_json::from_str(&view.emotional_state_json).unwrap_or(Value::Null);
            Ok(mood_payload(&state))
        }),
    )?;
    let hh = h.clone();
''')
s=R/"aone/ui_bridge/ui-bridge-v1.schema.json"; t=s.read_text()
m=re.search(r'\n( +)"emotion\.user_message": \{',t); pad=m[1]
block=f'\n{pad}"mood.current": {{\n{pad}  "type": "object",\n{pad}  "properties": {{"character_id": {{"type": "string", "minLength": 1, "maxLength": 128}}}},\n{pad}  "required": ["character_id"],\n{pad}  "additionalProperties": false\n{pad}}},'
t=t[:m.start()]+block+t[m.start():]
json.loads(t); s.write_text(t)

def old(path): return subprocess.check_output(["git","show","a0bcfb4db5da5054c803477ccb43f936bf11c788~1:"+path],text=True)
(R/"ui/src/chat/mood-wave.js").write_text(old("ui/src/chat/mood-wave.js").replace("Kira","AOne").replace("kira","aone"))
(R/"ui/src/chat/mood-wave.test.js").write_text(old("ui/src/chat/mood-wave.test.js").replace("Kira","AOne").replace("kira","aone"))
ms=old("ui/src/chat/MoodString.jsx").replace("kira","aone")
ms,n=re.subn(r'const value = getComputedStyle\(canvas\)\.getPropertyValue\("[^"]+"\)\.trim\(\);',"const value = getComputedStyle(canvas).color;",ms); assert n==1
(R/"ui/src/chat/MoodString.jsx").write_text(ms)
(R/"ui/src/chat/MoodCard.jsx").write_text('''import React, { useEffect, useState } from "react";
import { GlassSurface } from "../glass/GlassSurface.jsx";
import { MoodString } from "./MoodString.jsx";

const NAMES = {
  neutral: "معمولی", calm: "آرام", happy: "خوشحال", excited: "هیجان‌زده", playful: "بازیگوش", teasing: "شیطون",
  affectionate: "مهربون", grateful: "قدردان", hopeful: "امیدوار", content: "راضی", relieved: "آسوده",
  nostalgic: "دلتنگ", fearful: "نگران", sad: "غمگین", lonely: "تنها", guilty: "پشیمون", disappointed: "دلخور",
  angry: "عصبانی", frustrated: "کلافه", annoyed: "دمغ", jealous: "حسود", surprised: "متعجب", shy: "خجالتی",
  embarrassed: "خجالت‌زده", bored: "بی‌حوصله", curious: "کنجکاو", thinking: "تو فکر", confused: "گیج",
  proud: "مغرور", confident: "مطمئن", protective: "مراقب",
};

/** The companion's current emotion as a vibrating string. Re-read after each turn and every 30 s. */
export function MoodCard({ fa, call, characterId, busy }) {
  const [mood, setMood] = useState(null);
  useEffect(() => {
    if (!characterId || busy) return undefined;
    let live = true;
    const read = async () => {
      try {
        const next = await call("mood.current", { character_id: characterId }, characterId);
        if (live) setMood(next);
      } catch { /* keep the last known mood */ }
    };
    void read();
    const timer = window.setInterval(() => { if (!document.hidden) void read(); }, 30000);
    return () => { live = false; window.clearInterval(timer); };
  }, [call, characterId, busy]);
  const label = typeof mood?.label === "string" ? mood.label : "calm";
  return <GlassSurface className="aone-mood-card">
    <header><small>{fa ? "حال ای‌وان" : "AOne's mood"}</small><strong>{fa ? NAMES[label] || label : label}</strong></header>
    <MoodString emotion={label} level={typeof mood?.intensity === "number" ? mood.intensity : 0.3} />
  </GlassSurface>;
}
''')
w="ui/src/chat/ChatWorkspace.jsx"
sub(w,'import { GlassSurface } from "../glass/GlassSurface.jsx";\n','import { GlassSurface } from "../glass/GlassSurface.jsx";\nimport { MoodCard } from "./MoodCard.jsx";\n')
p=R/w; t=p.read_text()
i=t.index('className="aone-hero-actions"'); j=t.index("</GlassSurface>",i)+len("</GlassSurface>")
t=t[:j]+"\n      <MoodCard fa={fa} call={call} characterId={activeCharacterId} busy={isBusy} />"+t[j:]; p.write_text(t)

# 4) softer daylight, true black night
def parse(c):
    if c[0]=="#":
        h=c[1:]
        if len(h)<5: h="".join(x*2 for x in h)
        return [int(h[0:2],16),int(h[2:4],16),int(h[4:6],16)],None
    n=re.findall(r"[\d.]+",c); return [float(x) for x in n[:3]],(float(n[3]) if len(n)>3 else None)
def fmt(rgb,a):
    v=[max(0,min(255,round(x))) for x in rgb]
    return "#%02x%02x%02x"%tuple(v) if a is None else "rgba(%d,%d,%d,%g)"%(*v,a)
def tone(c,dark):
    (r,g,b),a=parse(c)
    h,l,s=colorsys.rgb_to_hls(r/255,g/255,b/255)
    chroma=(max(r,g,b)-min(r,g,b))/255
    if dark:
        if l>=.25 or (a is not None and l<.02): return c
        v=l*.45*255; return fmt((v,v,v*1.04),a)
    warm=20<=h*360<=75
    if l>.86 and (chroma<.06 or warm):
        v=l*.945*255; return fmt((v,v+.5,v+3),a)
    if warm and chroma>.2:
        return fmt([x*255 for x in colorsys.hls_to_rgb(h,l*.95,s*.5)],a)
    return c
PAIR=re.compile(r"light-dark\((#[0-9a-fA-F]+|rgba?\([^()]*\)),(#[0-9a-fA-F]+|rgba?\([^()]*\))\)")
for d in ("ui/src","ui/packages"):
    for p in (R/d).rglob("*.css"):
        if "node_modules" in p.parts or p.name=="liquid.css": continue
        t=p.read_text(); n=PAIR.sub(lambda m:f"light-dark({tone(m[1],False)},{tone(m[2],True)})",t)
        if n!=t: p.write_text(n)
q=R/"ui/src/liquid.css"; t=q.read_text()
def token(name,value):
    global t
    t,n=re.subn(r"(?m)^(  --th-%s:).*;$"%name,lambda m:m[1]+value+";",t,count=1); assert n==1,name
token("bg","light-dark(#e9eaee,#000000)")
token("panel","light-dark(rgba(250,250,252,.58),rgba(20,20,22,.66))")
token("raised","light-dark(rgba(253,253,255,.72),rgba(36,36,39,.72))")
token("line","light-dark(rgba(60,60,67,.12),rgba(255,255,255,.10))")
token("text","light-dark(#1c1c1e,#f2f2f4)")
token("muted","light-dark(#6b6b72,#9b9ba2)")
token("neon","light-dark(#8b7650,#a3203f)")
token("glow","light-dark(rgba(139,118,80,.22),rgba(163,32,63,.34))")
t=re.sub(r"html,body\{background:light-dark\([^{}]*\)\}","html,body{background:light-dark(#e9eaee,#000000)}",t)
i=t.index("  background:\n    radial-gradient"); j=t.index("var(--th-bg)!important;",i)
t=t[:i]+'''  background:
    radial-gradient(circle at 92% 6%,light-dark(rgba(214,190,140,.20),rgba(120,14,42,.16)),transparent 40%),
    radial-gradient(circle at 4% 60%,light-dark(rgba(168,190,228,.20),rgba(90,8,32,.10)),transparent 45%),
    '''+t[j:]
t=t.replace("light-dark(#8a6a1d,#e0607d)","light-dark(#6f5d3d,#e0607d)").replace("light-dark(#7a5a10,#e8899e)","light-dark(#66573c,#e8899e)")
t=t.replace("rgba(179,38,71,.10)","rgba(255,255,255,.03)").replace("light-dark(rgba(255,255,255,.72),rgba(30,22,26,.66))","light-dark(rgba(253,253,255,.72),rgba(28,28,30,.72))")
t+='''
/* Mood string under the portrait */
.aone-app .aone-chat-side-rail>.aone-mood-card{flex:0 0 auto!important;margin-top:8px;padding:10px 14px}
.aone-app .aone-mood-card header{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
.aone-app .aone-mood-card small{color:var(--th-muted)}
.aone-app .aone-mood-card strong{font-size:.85rem;color:var(--aone-accent-strong)}
.aone-app .aone-mood-string{display:block;width:100%;height:56px;color:var(--aone-accent-strong)}
'''
q.write_text(t)

# the owner asked for the emotion bar back, so this guard no longer forbids it
sub("ui/test/character-theme.test.js","AOne product mark and animated emotion presentation are absent from the UI","AOne product mark carries no portrait and the shell has no character switcher")
sub("ui/test/character-theme.test.js","|aone-side-people|aone-mood-card/","|aone-side-people/")
sub("ui/test/character-theme.test.js","  assert.doesNotMatch(chat, /MoodCard|MoodString|mood\\.current|emotionKeyOf/);\n","  assert.match(chat, /<MoodCard /);\n")
sub("rust/aone_ipc/tests/ipc.rs","command_names().count(), 108)","command_names().count(), 109)")
sub("rust/aone_ipc/tests/ipc.rs","unimplemented().len() == 107)","unimplemented().len() == 108)")
sub("Bugsbunny.md","## BUG-126 — تغییر سطح تلاش فکری برای هیچ‌یک از مدل‌ها اعمال نمی‌شود\n","## BUG-126 — تغییر سطح تلاش فکری برای هیچ‌یک از مدل‌ها اعمال نمی‌شود\n\n**2026-12-27 (Claude):** انتخاب effort حالا در همهٔ حالت‌های مسیریابی (Manual و Failover خاموش هم) به Adapter داده می‌شود. تأیید با درخواست واقعی روی Windows باقی است.\n")
