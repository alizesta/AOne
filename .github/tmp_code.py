import pathlib
def edit(p, old, new):
    q=pathlib.Path(p); t=q.read_text(); assert t.count(old)==1,(p,old); q.write_text(t.replace(old,new))
M="ui/src/chat/message-list.jsx"
edit(M,"export function listOf(value) {",'''/** Text with ``` fences shown as code blocks; an unclosed fence (still streaming) counts as code. */
export function messageBody(text) {
  if (typeof text !== "string" || !text.includes("```")) return <p dir="auto">{neonEmoji(text)}</p>;
  return text.split(/```/).map((part, index) => {
    if (index % 2 === 0) {
      const plain = part.replace(/^\\n+|\\n+$/g, "");
      return plain ? <p dir="auto" key={index}>{neonEmoji(plain)}</p> : null;
    }
    const [, language = "", code = part] = /^([\\w+#.-]*)\\r?\\n([\\s\\S]*)$/.exec(part) || [];
    const body = code.replace(/\\n$/, "");
    return <div className="aone-code" dir="ltr" key={index}>
      <div className="aone-code__head"><span>{language || "code"}</span>
        <button type="button" aria-label="Copy code" title="Copy code" onClick={() => void navigator.clipboard?.writeText(body)}><Icon name="copy" /></button></div>
      <pre><code>{body}</code></pre>
    </div>;
  });
}

export function listOf(value) {''')
edit(M,'<p dir="auto">{neonEmoji(message.role === "assistant" ? stripInternalEmotionPrefix(message.text) : message.text)}</p>',
     '{messageBody(message.role === "assistant" ? stripInternalEmotionPrefix(message.text) : message.text)}')
H="ui/packages/settings/src/HelpPanel.tsx"
q=pathlib.Path(H); t=q.read_text()
a=t.index('      <details className="aone-help__details"'); b=t.index('      </details>\n',a)+len('      </details>\n')
details=t[a:b]; t=t[:a]+t[b:]
mark='      {rows.length === 0\n'; assert t.count(mark)==1
t=t.replace(mark, details+mark); q.write_text(t)
edit(H,'''  const exportReport = () => run(async () => {''','''  // One copy with both boxes: the error list and the technical details.
  const copyAll = () => run(async () => {
    const [diagnostics, telemetry, mcp] = await Promise.all([
      client.call("diagnostics.snapshot"), client.call("telemetry.status"), client.call("mcp.list")
    ]);
    const all = { diagnostics: record(diagnostics).snapshot ?? diagnostics, telemetry, mcp };
    await navigator.clipboard.writeText([
      ...rows.map(row => [row.time, row.text].filter(Boolean).join("  ")),
      "", JSON.stringify(all, null, 2)
    ].join("\\n"));
    setStatus(fa ? "همه کپی شد." : "Everything copied.");
  });

  const exportReport = () => run(async () => {''')
edit(H,'''{fa ? "پاک‌کردن" : "Clear"}</GlassButton>
''','''{fa ? "پاک‌کردن" : "Clear"}</GlassButton>
        <GlassButton type="button" disabled={busy} onClick={() => void copyAll()}>{fa ? "کپی همه" : "Copy all"}</GlassButton>
''')
c=pathlib.Path("ui/src/liquid.css")
c.write_text(c.read_text()+"""/* Code blocks in chat. */
.aone-chat-card .aone-code{margin:6px 0;border-radius:12px;overflow:hidden;background:light-dark(rgba(40,44,60,.07),rgba(0,0,0,.45));text-align:left}
.aone-chat-card .aone-code__head{display:flex;justify-content:space-between;align-items:center;padding:2px 6px 2px 12px;font-size:.68rem;opacity:.75}
.aone-chat-card .aone-code__head button{display:inline-grid;place-items:center;width:28px;height:28px;border:0;background:none;color:inherit;cursor:pointer}
.aone-chat-card .aone-code pre{margin:0;padding:4px 12px 10px;overflow-x:auto;font:.76rem/1.6 ui-monospace,Consolas,monospace}
/* Technical details: a clear, full-width button above the error list. */
.aone-app .aone-help .aone-help__details{flex:0 0 auto}
.aone-app .aone-help .aone-help__details>summary{display:flex;align-items:center;justify-content:space-between;min-height:36px;cursor:pointer;font-weight:600;list-style:none;user-select:none}
.aone-app .aone-help .aone-help__details>summary::-webkit-details-marker{display:none}
.aone-app .aone-help .aone-help__details>summary::after{content:"▾";font-size:1rem}
.aone-app .aone-help .aone-help__details[open]>summary::after{content:"▴"}
""")
