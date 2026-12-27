import pathlib
def edit(p, old, new):
    q=pathlib.Path(p); t=q.read_text(); assert t.count(old)==1,(p,old); q.write_text(t.replace(old,new))

# 1) Live turns are saved to "conv-live-voice": show them in the chat while Live runs.
edit("ui/src/chat/ChatWorkspace.jsx", "  const waitForLiveReady = async (characterId) => {", '''  // Live turns are saved by the Host; follow that conversation while a session runs.
  useEffect(() => {
    if (!liveActive) return undefined;
    const liveId = "conv-live-voice";
    let seen = null;
    let switched = false;
    let busy = false;
    const timer = window.setInterval(async () => {
      if (busy) return;
      busy = true;
      try {
        const characterId = activeCharacterRef.current;
        let last = "";
        try {
          last = String(listOf(await call("chat.get_messages", { character_id: characterId, conversation_id: liveId, limit: 1 }, characterId))[0]?.id ?? "");
        } catch { /* no live turn has been saved yet */ }
        if (seen === null || last === seen) { seen = last; return; }
        if (activeConversationRef.current === liveId) {
          await loadMessages(characterId, liveId);
        } else if (!switched && !requestIdRef.current && !document.querySelector(".aone-composer textarea")?.value) {
          switched = true;
          await loadConversations(characterId, liveId);
        }
        seen = last;
      } catch { /* try again on the next tick */ } finally { busy = false; }
    }, 2000);
    return () => window.clearInterval(timer);
  }, [liveActive, call, loadMessages, loadConversations]);
  const waitForLiveReady = async (characterId) => {''')

# 3) Let the Live model think a little, and tell it to use what it sees.
edit("rust/aone_host/src/device.rs", '''    json!({
        "setup": {''', '''    let mut payload = json!({
        "setup": {''')
edit("rust/aone_host/src/device.rs", '''                "parts": [{ "text": instruction }]
            }
        }
    }).to_string()''', '''                "parts": [{ "text": instruction }]
            }
        }
    });
    // These models default to minimal thinking, which makes screen help shallow. Others reject the field.
    if ["gemini-4-live", "gemini-live-1"].contains(&model.trim_start_matches("models/")) {
        payload["setup"]["generationConfig"]["thinkingConfig"] = json!({ "thinkingLevel": "LOW" });
    }
    payload.to_string()''')
edit("rust/aone_host/src/device.rs", "    let web_search = setting_value(settings, \"web_search\")", '''    instruction.push_str("\\n\\nWhen screen frames arrive, read them closely (text, numbers, buttons, game state) and answer \\
        with concrete details and a useful next step, like a knowledgeable friend. If something is unreadable, say so.");
    let web_search = setting_value(settings, "web_search")''')

# 4) Calm "seeing" eyes instead of neon glow.
q=pathlib.Path("ui/src/liquid.css")
q.write_text(q.read_text()+"""/* Seeing eyes: a calm tint, no neon glow. */
html[data-aone-companion] .aone-companion-window .aone-cat.is-seeing ellipse{fill:light-dark(#4f7f6c,#a9cdbd);filter:none}
""")

