import pathlib
def edit(p, old, new):
    q=pathlib.Path(p); t=q.read_text(); assert t.count(old)==1,(p,old); q.write_text(t.replace(old,new))
edit("rust/aone_host/src/live_tool_port.rs", "without asking the owner to switch to chat.\";",
 "without asking the owner to switch to chat. Never ask the owner what game, app, video or character is on screen: find out yourself. Call desktop_windows and desktop_screen to read the focused window's title (the window whose hwnd matches focus=), and when Google Search is available look up the game, place and characters from that title plus what you see (HUD text, subtitles, outfit). Do this as soon as something new appears, then talk about it by name: the character, the quest, the story and useful tips, without spoilers unless asked. If you still cannot tell, give your best guess and say it is a guess.\";")
edit("rust/aone_voice_live_bridge/src/transport.rs", "describe the screen and never repeat yourself.",
 "describe the screen and never repeat yourself. Speak about the game by name and never ask what the game or \\\nwho a character is; find out from the window title and web search.")
