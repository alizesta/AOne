import pathlib
def sub(path, old, new, count=1):
    p = pathlib.Path(path); s = p.read_text(encoding="utf-8")
    assert s.count(old) == count, (path, old[:60], s.count(old))
    p.write_text(s.replace(old, new), encoding="utf-8")

sub("rust/aone_host/src/lib.rs", "pub mod bootstrap;\n", "pub mod bootstrap;\nmod live_history_spool;\n")
B = "rust/aone_host/src/bootstrap.rs"
sub(B, '''struct LiveHistoryTurn {
    turn_id: String,
    role: String,
    text: String,
}

''', "")
sub(B, "use crate::identity::RequestRegistryCanceller;\n", "use crate::identity::RequestRegistryCanceller;\nuse crate::live_history_spool::{LiveHistorySpool, LiveHistoryTurn};\n")
sub(B, '''        voice_store: Arc<dyn crate::chat::ChatStore>,
    ) -> (Self, std::sync::mpsc::Sender<LiveHistoryTurn>) {
        let (turns, incoming) = std::sync::mpsc::channel::<LiveHistoryTurn>();
''', '''        voice_store: Arc<dyn crate::chat::ChatStore>,
        replay: Vec<LiveHistoryTurn>,
    ) -> (Self, std::sync::mpsc::Sender<LiveHistoryTurn>) {
        let (turns, incoming) = std::sync::mpsc::channel::<LiveHistoryTurn>();
        // Turns an earlier run never committed go first, in their original order.
        for turn in replay {
            let _ = turns.send(turn);
        }
''')
s = pathlib.Path(B).read_text(encoding="utf-8")
start = s.index("                        if let Err(error) =\n                            persist_live_history_turn(")
end = s.index("                    Err(std::sync::mpsc::RecvTimeoutError::Timeout)\n", start)
block = s[start:end]
body = block[block.index("                            eprintln!"):block.rindex("                        }\n                    }\n")]
body = body.replace("after 5 attempts (turn={}, role={}): {error}", "after 5 attempts, kept for the next start (turn={}, role={}): {error}")
new = '''                        match persist_live_history_turn(&store, voice_store.as_ref(), &turn) {
                            Ok(_) => {
                                if let Some(path) = &turn.spooled {
                                    let _ = std::fs::remove_file(path);
                                }
                            }
                            Err(error) => {
''' + "".join("    " + line + "\n" if line else "\n" for line in body.rstrip("\n").split("\n")) + '''                            }
                        }
                    }
'''
pathlib.Path(B).write_text(s[:start] + new + s[end:], encoding="utf-8")
sub(B, '''    let (voice_history_writer, turns) = VoiceHistoryWriter::spawn(store.clone(), voice_store);
    let record''', '''    let spool = LiveHistorySpool::new(spool_dir);
    let (voice_history_writer, turns) =
        VoiceHistoryWriter::spawn(store.clone(), voice_store, spool.pending());
    let record''')
sub(B, '''            let turn = LiveHistoryTurn {
                turn_id: turn_id.to_owned(),
                role: role.to_owned(),
                text: text.to_owned(),
            };
''', '''            let mut turn = LiveHistoryTurn {
                turn_id: turn_id.to_owned(),
                role: role.to_owned(),
                text: text.to_owned(),
                spooled: None,
            };
            // Written before queueing, so a crash before the commit replays it at the next start.
            match spool.save(&turn) {
                Ok(path) => turn.spooled = Some(path),
                Err(error) => {
                    eprintln!("AOne: Live transcript spool failed (turn={turn_id}): {error}")
                }
            }
''')
sub(B, '''        let (writer, sender) = VoiceHistoryWriter::spawn(Arc::clone(&store), voice_store);
        sender.send(LiveHistoryTurn {
            turn_id: "live-drain-test-1".to_owned(),
            role: "user".to_owned(),
            text: "queued transcript must be saved".to_owned(),
        }).unwrap();''', '''        let (writer, sender) = VoiceHistoryWriter::spawn(Arc::clone(&store), voice_store, Vec::new());
        sender.send(LiveHistoryTurn {
            turn_id: "live-drain-test-1".to_owned(),
            role: "user".to_owned(),
            text: "queued transcript must be saved".to_owned(),
            spooled: None,
        }).unwrap();''')
sub(B, '''    fn live_history_writer_drains_queued_turns_before_shutdown() {''', '''    fn a_turn_left_by_a_crash_is_committed_once_and_released() {
        let directory = tempfile::tempdir().unwrap();
        let store = Arc::new(SqliteChatStore::open(&directory.path().join("chat.db")).unwrap());
        let spool = LiveHistorySpool::new(directory.path().join("spool"));
        let turn = |id: &str, text: &str| LiveHistoryTurn {
            turn_id: id.to_owned(),
            role: "user".to_owned(),
            text: text.to_owned(),
            spooled: None,
        };
        // Saved but never committed: the process died here. A broken file is skipped.
        spool.save(&turn("t1", "first")).unwrap();
        spool.save(&turn("t2", "second")).unwrap();
        std::fs::write(directory.path().join("spool").join("bad.json"), "{").unwrap();
        let left: Vec<String> = spool.pending().into_iter().map(|t| t.text).collect();
        assert_eq!(left, ["first", "second"]);
        let stale = spool.pending();
        for replay in [spool.pending(), stale] {
            let voice_store: Arc<dyn crate::chat::ChatStore> = store.clone();
            let (writer, sender) =
                VoiceHistoryWriter::spawn(Arc::clone(&store), voice_store, replay);
            drop(sender);
            drop(writer);
        }
        assert!(spool.pending().is_empty());
        let rows = store
            .recent("kira", crate::history::LIVE_VOICE_CONVERSATION, 10)
            .unwrap();
        assert_eq!(rows.len(), 2);
    }

    #[test]
    fn live_history_writer_drains_queued_turns_before_shutdown() {''')
sub(B, """    memory: aone_app::memory_emotion::MemoryHandle,
) -> VoiceHistoryWriter {""", """    memory: aone_app::memory_emotion::MemoryHandle,
    spool_dir: PathBuf,
) -> VoiceHistoryWriter {""")
sub(B, """            store,
            memory,
        );""", """            store,
            memory,
            cfg.data_dir.join("live-history-spool"),
        );""")
# 6beb158 dropped this parameter from the constructor but not from the call, which broke the build.
s = pathlib.Path(B).read_text(encoding="utf-8")
at = s.find("VisionRuntimeGuidance::new(")
stale = "        capture.clone(),\n"
end = s.index(")));", at)
if stale in s[at:end]:
    s = s[:at] + s[at:end].replace(stale, "", 1) + s[end:]
    pathlib.Path(B).write_text(s, encoding="utf-8")
V = pathlib.Path("rust/aone_host/src/vision_runtime.rs")
v = V.read_text(encoding="utf-8")
V.write_text(v.replace("VisionRuntimeGuidance::new(voice, vision, capture, enabled);", "VisionRuntimeGuidance::new(voice, vision, enabled);"), encoding="utf-8")

# Ledger: 8, 13 and 14 leave the bug list; 8 and 14 wait for the owner's check.
def load(n): return pathlib.Path(n).read_text(encoding="utf-8").split("\n")
def save(n, L): pathlib.Path(n).write_text("\n".join(L), encoding="utf-8")
def one(L, prefix):
    hits = [i for i, l in enumerate(L) if l.startswith(prefix)]
    assert len(hits) == 1, (prefix, len(hits))
    return hits[0]
L = load("Bugsbunny.md")
for number in (8, 13, 14):
    del L[one(L, "| %d |" % number)]
    start = one(L, "## %d. " % number)
    end = next((j for j in range(start + 1, len(L)) if L[j].startswith("## ")), len(L))
    del L[start:end]
save("Bugsbunny.md", L)
T = load("LOCAL_TESTER.md")
T[one(T, "| BUG-126 |") + 1:one(T, "| BUG-126 |") + 1] = [
    "| BUG-008 | عنوان موضوعی گفتگو | چند پیام بنویس تا عنوان دقیق‌تر شود؛ دستی تغییر نامش بده و ببین بازنویسی نمی‌شود. |",
    "| BUG-014 | متن Live پس از بسته‌شدن ناگهانی | وسط گفتگوی Live برنامه را ببند (End task) و باز کن؛ متن نوبت‌ها باید در گفتگوی صدا باشد. |",
]
save("LOCAL_TESTER.md", T)
