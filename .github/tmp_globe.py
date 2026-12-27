import pathlib
def edit(p, old, new):
    q=pathlib.Path(p); t=q.read_text(); assert t.count(old)==1,(p,old); q.write_text(t.replace(old,new))
edit("ui/packages/icons/src/index.tsx",'  eye: "M2 12s4-7','  globe: "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18",\n  eye: "M2 12s4-7')
C="ui/src/chat/ChatWorkspace.jsx"
edit(C,"setWebSearch(Boolean(settings.web_search));","setWebSearch(settings.web_search !== false);")
q=pathlib.Path(C); t=q.read_text()
mark='<Icon name="eye" /></button>\n'; assert t.count(mark)==1
t=t.replace(mark, mark+'''            <button className={webSearch ? "aone-composer-tool is-on" : "aone-composer-tool"} type="button" aria-pressed={webSearch} disabled={!bridgeReady || loading}
              title={webSearch ? (fa ? "جست‌وجوی وب روشن است" : "Web search is on") : (fa ? "جست‌وجوی وب خاموش است" : "Web search is off")}
              aria-label={text.webSearch} onClick={() => void updateSearchSetting("web_search", !webSearch)}><Icon name="globe" /></button>
''')
q.write_text(t)
