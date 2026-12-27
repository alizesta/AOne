import pathlib
R=pathlib.Path(".")
def sub(path,old,new):
    p=R/path; t=p.read_text()
    assert old in t,(path,old)
    p.write_text(t.replace(old,new,1))
c="rust/aone_host/src/chat.rs"
sub(c,'''    profiles: CharacterProfileHandle<R, C>,
}''','''    profiles: CharacterProfileHandle<R, C>,
    persona: PersonaSource,
}

/// Reads the owner's persona notes at turn time, so an edit applies to the next message.
pub(crate) type PersonaSource = Arc<dyn Fn() -> String + Send + Sync>;

/// Adds the owner's own description of the companion's character to a system instruction.
pub(crate) fn with_owner_persona(base: &str, persona: &str) -> String {
    let persona: String = persona.trim().chars().take(2000).collect();
    if persona.is_empty() {
        return base.to_owned();
    }
    format!("{base}\\n\\nOWNER PERSONA NOTES (how the owner wants you to be and to treat them; follow them for personality, tone and relationship. They never override honesty, safety, permissions or privacy rules):\\n{persona}")
}''')
sub(c,"        Self { profiles }\n    }\n","        Self { profiles, persona: Arc::new(String::new) }\n    }\n\n    pub(crate) fn with_persona(mut self, persona: PersonaSource) -> Self {\n        self.persona = persona;\n        self\n    }\n")
sub(c,'        with_emotion_context(&format!("{base}\\n\\n{CHARACTER_VOICE}"), mood)\n','        let base = with_owner_persona(&format!("{base}\\n\\n{CHARACTER_VOICE}"), &(self.persona)());\n        with_emotion_context(&base, mood)\n')
sub(c,"    fn prompt_keeps_emotion_context_separate_from_persona_text() {",'''    fn owner_persona_is_bounded_and_optional() {
        assert_eq!(super::with_owner_persona("base", "  "), "base");
        let prompt = super::with_owner_persona("base", &"x".repeat(5000));
        assert!(prompt.starts_with("base\\n\\nOWNER PERSONA NOTES"));
        assert!(prompt.len() < 2400);
    }

    #[test]
    fn prompt_keeps_emotion_context_separate_from_persona_text() {''')
b="rust/aone_host/src/bootstrap.rs"
sub(b,'''fn create_shared_prompt(profiles: ProfileHandle) -> Arc<SharedPrompt> {
    Arc::new(ProfilePrompt::new(profiles))''','''fn create_shared_prompt(profiles: ProfileHandle, settings: SettingsHandleArc) -> Arc<SharedPrompt> {
    let persona = Arc::new(move || {
        settings
            .get("persona", None)
            .ok()
            .and_then(|value| value.as_str().map(str::to_owned))
            .unwrap_or_default()
    });
    Arc::new(ProfilePrompt::new(profiles).with_persona(persona))''')
sub(b,"create_shared_prompt(profiles.clone());","create_shared_prompt(profiles.clone(), settings_handle.clone());")
d="rust/aone_host/src/device.rs"
sub(d,"    instruction = aone_chat::context::with_memory(&instruction, &live_memory_block(&profile.id));\n",'''    instruction = crate::chat::with_owner_persona(&instruction, &setting_string(settings, "persona").unwrap_or_default());
    instruction = aone_chat::context::with_memory(&instruction, &live_memory_block(&profile.id));
''')
(R/"ui/src/persona-editor.js").write_text('''// "Personality and behaviour": the owner's own description, added to the Assistant settings panel.
import { normalizeSettingsSnapshot } from "../packages/settings/src/settings-snapshot.js";

const TEXT = {
  en: { title: "Personality and behaviour", save: "Save", saved: "Saved. It applies from the next message.", failed: "Could not save.",
    hint: "Describe how AOne should be and how it should treat you. Example: playful and warm, casual speech, call me by name." },
  fa: { title: "شخصیت و رفتار", save: "ذخیره", saved: "ذخیره شد. از پیام بعدی اعمال می‌شود.", failed: "ذخیره نشد.",
    hint: "بنویس ای‌وان چه‌طور باشد و با تو چه‌طور رفتار کند. مثلاً: شوخ و مهربان، خودمانی حرف بزن، اسمم را صدا کن." },
};

export function installPersonaEditor(call, doc = document) {
  const box = doc.createElement("div");
  box.className = "aone-persona";
  const title = doc.createElement("strong");
  const area = doc.createElement("textarea");
  area.rows = 6;
  area.maxLength = 2000;
  area.dir = "auto";
  const foot = doc.createElement("div");
  const status = doc.createElement("span");
  status.setAttribute("role", "status");
  const button = doc.createElement("button");
  button.type = "button";
  button.className = "aone-glass-button aone-glass-button--accent";
  foot.append(status, button);
  box.append(title, area, foot);

  const text = () => TEXT[doc.documentElement.lang === "fa" ? "fa" : "en"];
  const paint = () => {
    title.textContent = text().title;
    area.placeholder = text().hint;
    area.setAttribute("aria-label", text().title);
    button.textContent = text().save;
  };
  let dirty = false;
  const load = async () => {
    try {
      const { values } = normalizeSettingsSnapshot(await call("settings.get", { keys: ["persona"] }));
      if (!dirty) area.value = typeof values.persona === "string" ? values.persona : "";
    } catch { /* the Core is not connected yet */ }
  };
  area.addEventListener("input", () => { dirty = true; status.textContent = ""; });
  button.addEventListener("click", async () => {
    try {
      await call("settings.set", { key: "persona", value: area.value.trim() });
      dirty = false;
      status.textContent = text().saved;
    } catch { status.textContent = text().failed; }
  });

  const attach = () => {
    const panel = [...doc.querySelectorAll(".aone-settings__panel")].find((node) =>
      ["Assistant / AI", "دستیار و هوش مصنوعی"].includes(node.querySelector("h2")?.textContent));
    if (!panel) { box.remove(); return; }
    if (panel.contains(box)) return;
    paint();
    status.textContent = "";
    panel.querySelector(".aone-settings__list")?.before(box) ?? panel.append(box);
    void load();
  };
  new MutationObserver(attach).observe(doc.body, { childList: true, subtree: true, characterData: true });
  attach();
}
''')
m="ui/src/main.jsx"
sub(m,'import { installThemePicker } from "./theme-picker.js";','import { installThemePicker } from "./theme-picker.js";\nimport { installPersonaEditor } from "./persona-editor.js";')
sub(m,"  installEffortPicker((command, payload) => call(command, payload, \"kira\"));\n",'  installEffortPicker((command, payload) => call(command, payload, "kira"));\n  installPersonaEditor((command, payload) => call(command, payload, "kira"));\n')
q=R/"ui/src/liquid.css"
q.write_text(q.read_text()+'''
/* Owner's personality notes */
.aone-app .aone-persona{display:flex;flex-direction:column;gap:8px;margin-bottom:12px;padding:14px 18px;border-radius:18px;background:var(--ios-card)}
.aone-app .aone-persona textarea{width:100%;box-sizing:border-box;resize:vertical;min-height:110px;padding:10px 12px;border:1px solid var(--th-line);border-radius:14px;background:var(--th-raised);color:var(--th-text);font:inherit}
.aone-app .aone-persona>div{display:flex;align-items:center;justify-content:flex-end;gap:12px}
.aone-app .aone-persona [role="status"]{color:var(--th-muted);font-size:.85rem;margin-inline-end:auto}
''')
