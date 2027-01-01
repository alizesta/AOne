import pathlib
def sub(path, old, new, count=1):
    p = pathlib.Path(path); s = p.read_text(encoding="utf-8")
    assert s.count(old) == count, (path, old[:60], s.count(old))
    p.write_text(s.replace(old, new), encoding="utf-8")

# BUG-015 was fixed by another agent; it still lacked a test.
sub("rust/aone_host/tests/sqlite_store.rs", '''        call("chat.list_conversations", json!({"character_id": "ren"}))["ok"],
        json!(false)
    );
}
''', '''        call("chat.list_conversations", json!({"character_id": "ren"}))["ok"],
        json!(false)
    );
    // BUG-015: a broken database is an error, not an empty history.
    store
        .create_conversation("kira", "conv-live-voice", "", &json!({}))
        .unwrap();
    let raw = Connection::open(d.path().join("c.db")).unwrap();
    raw.execute_batch("PRAGMA foreign_keys=OFF; DROP TABLE messages;")
        .unwrap();
    for cursor in ["after_id", "before_id"] {
        let mut payload = json!({"character_id": "kira", "conversation_id": "conv-live-voice"});
        payload[cursor] = json!(5);
        let broken = call("chat.get_messages", payload);
        assert_eq!(broken["error"]["code"], json!("history_read_failed"));
    }
}
''')

# BUG-013
W = "rust/aone_host/src/chat/worker.rs"
sub(W, '''                let reply_saved = if let Ok(id) =
                    self.store
                        .append_turn(character, &job.conversation, "assistant", &text, &rid)
                {
                    self.emit(
                        "message_saved",
                        job,
                        json!({"request_id": rid, "role": "assistant", "message_id": id}),
                    );
                    true
                } else {
                    false
                };
                if reply_saved {
''', '''                // A failed append rolls back, so retrying cannot duplicate the reply (BUG-013).
                let saved = (0..3u64).find_map(|attempt| {
                    std::thread::sleep(std::time::Duration::from_millis(attempt * 100));
                    self.store
                        .append_turn(character, &job.conversation, "assistant", &text, &rid)
                        .ok()
                });
                let Some(id) = saved else {
                    finish(
                        Status::Failed,
                        "request_failed",
                        json!({"code": "reply_not_saved", "retryable": false, "route_id": route_id,
                            "detail": "the reply was generated but could not be saved"}),
                        Outcome::Failed,
                        &text,
                    );
                    return;
                };
                self.emit(
                    "message_saved",
                    job,
                    json!({"request_id": rid, "role": "assistant", "message_id": id}),
                );
                {
''')
C = "rust/aone_host/tests/chat.rs"
sub(C, '''    AtomicBool,
);
impl ChatStore for Mem {''', '''    AtomicBool,
    std::sync::atomic::AtomicUsize,
);
impl ChatStore for Mem {''')
sub(C, '''    fn append(&self, c: &str, conv: &str, role: &str, text: &str) -> Result<u64, String> {
        let mut g = self.0.lock().unwrap();''', '''    fn append(&self, c: &str, conv: &str, role: &str, text: &str) -> Result<u64, String> {
        let failures = |left: usize| left.checked_sub(1);
        if role == "assistant"
            && self
                .3
                .fetch_update(Ordering::SeqCst, Ordering::SeqCst, failures)
                .is_ok()
        {
            return Err("disk full".into());
        }
        let mut g = self.0.lock().unwrap();''')
sub(C, '''#[test]
fn per_session_fifo_queues_and_bounds() {''', '''#[test]
fn an_unsaved_reply_is_a_failure_not_a_success() {
    let r = rig(4);
    let sid = open(&r);
    r.store.3.store(usize::MAX, Ordering::SeqCst);
    submit(&r, &sid, "hello");
    let ev = events_until(&r, 1);
    assert!(!kinds(&ev).contains(&"request_completed"), "{ev:?}");
    assert!(
        ev.iter().any(|e| e.1["code"] == json!("reply_not_saved")),
        "{ev:?}"
    );
}

#[test]
fn a_transient_save_failure_is_retried_without_a_duplicate_reply() {
    let r = rig(4);
    let sid = open(&r);
    r.store.3.store(1, Ordering::SeqCst);
    submit(&r, &sid, "hello");
    let ev = events_until(&r, 1);
    assert!(kinds(&ev).contains(&"request_completed"), "{ev:?}");
    let rows = r.store.0.lock().unwrap();
    assert_eq!(rows.iter().filter(|m| m.2 == "assistant").count(), 1);
}

#[test]
fn per_session_fifo_queues_and_bounds() {''')

# BUG-012
G = "rust/aone_chat/src/gateway.rs"
sub(G, '''        let (outcome, attempts) = self.drive(
            plan,
            request.replay_policy,
            cancel,''', '''        let (outcome, attempts) = self.drive(
            plan,
            request.replay_policy,
            false,
            cancel,''')
sub(G, '''        self.drive(
            &visual_plan,
            request.replay_policy,
            cancel,''', '''        self.drive(
            &visual_plan,
            request.replay_policy,
            !history.is_empty(),
            cancel,''')
sub(G, '''        replay_policy: ReplayPolicy,
        cancel: &AtomicBool,
        emit: &mut dyn FnMut(&str),
        call: &mut dyn FnMut(''', '''        replay_policy: ReplayPolicy,
        may_be_empty: bool,
        cancel: &AtomicBool,
        emit: &mut dyn FnMut(&str),
        call: &mut dyn FnMut(''')
sub(G, '''                    return (TurnOutcome::Cancelled { partial }, attempts);
                }
                match result {''', '''                    return (TurnOutcome::Cancelled { partial }, attempts);
                }
                // Nothing at all is not an answer: fail over instead of saving a blank reply.
                // After tool calls the tool loop judges the whole turn (BUG-012).
                let result = result.and_then(|output| {
                    let blank = output.calls.is_empty()
                        && output.text.trim().is_empty()
                        && partial.trim().is_empty();
                    if blank && !may_be_empty {
                        Err(ProviderError::new(
                            "empty_response",
                            "the model returned an empty reply",
                            true,
                        ))
                    } else {
                        Ok(output)
                    }
                });
                match result {''')
sub("rust/aone_chat/src/tools.rs", '''                        text.push_str(&note);
                    }
                    return (Outcome::Completed { route_id, text }, exchanges);''', '''                        text.push_str(&note);
                    }
                    if text.trim().is_empty() {
                        let error = ProviderError::new(
                            "empty_response",
                            "the model returned an empty reply",
                            true,
                        );
                        let partial = String::new();
                        return (Outcome::Failed { error, partial }, exchanges);
                    }
                    return (Outcome::Completed { route_id, text }, exchanges);''')
O = "rust/aone_providers/src/openai.rs"
sub(O, "        let mut finished = false;\n", "        let mut finish: Option<String> = None;\n")
sub(O, '''            if data == "[DONE]" {
                finished = true;
''', '''            if data == "[DONE]" {
''')
sub(O, '''            finished |= v["choices"][0]["finish_reason"].is_string();
''', '''            if let Some(reason) = v["choices"][0]["finish_reason"].as_str() {
                finish = Some(reason.to_owned());
            }
''')
sub(O, '''            // A dropped connection must not pass a half answer off as complete.
            if !finished {
                return Err(ProviderError::new("stream_incomplete", "provider stream ended early", true));
            }
''', '''            // A dropped connection or a cut-off answer must not pass as complete.
            match finish.as_deref() {
                None => return Err(ProviderError::new("stream_incomplete", "provider stream ended early", true)),
                Some("length") => return Err(ProviderError::new("response_truncated", "the reply hit the output limit", false)),
                Some("content_filter") => return Err(ProviderError::new("blocked", "the provider filtered the reply", false)),
                Some(_) => {}
            }
''')
A = "rust/aone_providers/src/anthropic.rs"
sub(A, "        let mut finished = false;\n", "        let mut finished = false;\n        let mut stop: Option<String> = None;\n")
sub(A, '''                Some("message_stop") => {''', '''                Some("message_delta") => {
                    if let Some(reason) = v["delta"]["stop_reason"].as_str() {
                        stop = Some(reason.to_owned());
                    }
                }
                Some("message_stop") => {''')
sub(A, '''                return Err(ProviderError::new("stream_incomplete", "provider stream ended early", true));
            }
''', '''                return Err(ProviderError::new("stream_incomplete", "provider stream ended early", true));
            }
            match stop.as_deref() {
                Some("max_tokens" | "model_context_window_exceeded") => return Err(ProviderError::new("response_truncated", "the reply hit the output limit", false)),
                Some("refusal") => return Err(ProviderError::new("blocked", "the provider refused the request", false)),
                Some("pause_turn") => return Err(ProviderError::new("response_incomplete", "the provider paused before finishing", false)),
                _ => {}
            }
''')

# UI for BUG-012/013
J = "ui/src/chat/ChatWorkspace.jsx"
sub(J, '''        void refreshAndClearStreamingText(completedGeneration);
        if (type === "request_failed") {''', '''        // A reply that is cut off or not saved exists only on screen, so it stays there.
        const onlyOnScreen = type === "request_failed" && ["reply_not_saved", "response_truncated"].includes(event.payload?.code);
        void (onlyOnScreen ? refreshActiveConversation(completedGeneration) : refreshAndClearStreamingText(completedGeneration));
        if (type === "request_failed") {''')
s = pathlib.Path(J).read_text(encoding="utf-8")
start = s.index("            response_truncated: fa ?")
end = s.index("\n", start)
pathlib.Path(J).write_text(s[:start] + '''            response_truncated: fa ? "پاسخ به سقف توکن خروجی رسید و کامل نیست. درخواست را کوتاه‌تر یا در چند بخش بفرست." : "The answer hit the output token limit and is incomplete. Shorten the request or split it into parts.",
            empty_response: fa ? "مدل پاسخ خالی برگرداند. دوباره تلاش کن." : "The model returned an empty reply. Try again.",
            blocked: fa ? "ارائه‌دهنده پاسخ را به دلیل سیاست ایمنی متوقف کرد." : "The provider stopped the reply for a safety or policy reason.",
            reply_not_saved: fa ? "پاسخ ساخته شد ولی ذخیره نشد. پیش از پیام بعدی آن را کپی کن." : "The reply was generated but not saved. Copy it before sending another message.",''' + s[end:], encoding="utf-8")

# Provider fixtures now end like real streams, plus the new failure cases.
P = "rust/aone_providers/tests/providers.rs"
sub(P, r'''{\"delta\":{\"content\":\"lam\"}}]}\n\ndata: [DONE]''', r'''{\"delta\":{\"content\":\"lam\"},\"finish_reason\":\"stop\"}]}\n\ndata: [DONE]''')
sub(P, r'''}}]}}]}\n\ndata: [DONE]''', r'''}}]}}]}\n\ndata: {\"choices\":[{\"delta\":{},\"finish_reason\":\"tool_calls\"}]}\n\ndata: [DONE]''')
p = pathlib.Path(P)
p.write_text(p.read_text(encoding="utf-8") + r'''
fn sse(events: String) -> &'static str {
    let response = format!("HTTP/1.1 200 OK\r\nConnection: close\r\n\r\n{events}");
    Box::leak(response.into_boxed_str())
}

#[test]
fn a_cut_off_or_filtered_stream_is_never_a_success() {
    for (finish, kind) in [
        ("null", "stream_incomplete"),
        ("\"length\"", "response_truncated"),
        ("\"content_filter\"", "blocked"),
    ] {
        let (url, _) = serve(sse(format!(
            "data: {{\"choices\":[{{\"delta\":{{\"content\":\"hi\"}},\"finish_reason\":{finish}}}]}}\n\ndata: [DONE]\n\n"
        )));
        let (result, _) = run(&aone_providers::openai::OpenAiProvider::new(
            &url,
            Arc::new(Key(None)),
            false,
        ));
        assert_eq!(result.unwrap_err().kind, kind);
    }
    for (reason, kind) in [
        ("max_tokens", "response_truncated"),
        ("refusal", "blocked"),
        ("pause_turn", "response_incomplete"),
    ] {
        let (url, _) = serve(sse(format!(
            "data: {{\"type\":\"message_delta\",\"delta\":{{\"stop_reason\":\"{reason}\"}}}}\n\ndata: {{\"type\":\"message_stop\"}}\n\n"
        )));
        let (result, _) = run(&aone_providers::anthropic::AnthropicProvider::new(
            &url,
            Arc::new(Key(Some("k"))),
        ));
        assert_eq!(result.unwrap_err().kind, kind);
    }
}
''', encoding="utf-8")

sub("rust/aone_chat/tests/chat.rs", '''#[test]
fn failover_to_next_route_after_timeout() {''', '''#[test]
fn an_empty_reply_fails_over_instead_of_completing() {
    let (g, f, _) = gw(
        vec![
            ("a", Ok((vec![], String::new()))),
            ("b", Ok((vec![], "real".into()))),
        ],
        None,
    );
    let (o, _) = g.run(&plan(), &mreq(false), &AtomicBool::new(false), &mut |_| {});
    let expected = Outcome::Completed {
        route_id: "b".into(),
        text: "real".into(),
    };
    assert_eq!(o, expected);
    assert_eq!(*f.calls.lock().unwrap(), ["a", "b"]);
}

#[test]
fn failover_to_next_route_after_timeout() {''')

# Ledger: 12, 15 and 18 are closed; 13 keeps one limit for the owner to judge.
def load(n): return pathlib.Path(n).read_text(encoding="utf-8").split("\n")
def save(n, L): pathlib.Path(n).write_text("\n".join(L), encoding="utf-8")
def one(L, prefix):
    hits = [i for i, l in enumerate(L) if l.startswith(prefix)]
    assert len(hits) == 1, (prefix, len(hits))
    return hits[0]
def section(L, number):
    start = one(L, "## %d. " % number)
    return start, next((j for j in range(start + 1, len(L)) if L[j].startswith("## ")), len(L))

B = load("Bugsbunny.md")
for number in (12, 15, 18):
    del B[one(B, "| %d |" % number)]
    start, end = section(B, number)
    del B[start:end]
i = one(B, "| 13 |")
B[i] = B[i].replace("[~]", "[a]")
start, end = section(B, 13)
j = next(j for j in range(start, end) if B[j].startswith("**وضعیت:**"))
B[j] = "**وضعیت:** [a] — فقط تصمیم مالک دربارهٔ محدودیت پایین باقی است  "
k = max(k for k in range(start, end) if B[k].startswith("**پذیرش:**"))
B.insert(k + 1, "\n**انجام شد (کلاود ۳):** ذخیره تا سه بار تکرار می‌شود و اگر نشود درخواست با `reply_not_saved` ناموفق است. محدودیت: پاسخِ ذخیره‌نشده فقط روی صفحه می‌ماند و با بستن برنامه از دست می‌رود.")
save("Bugsbunny.md", B)
T = load("LOCAL_TESTER.md")
T.insert(one(T, "| BUG-011") + 1, "| BUG-018 | ورود با گوگل | ورود موفق شود و پس از بستن و بازکردن اپ باقی بماند. |")
save("LOCAL_TESTER.md", T)
