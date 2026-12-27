import pathlib
def edit(p, old, new):
    q=pathlib.Path(p); t=q.read_text(); assert t.count(old)==1,(p,old); q.write_text(t.replace(old,new))
edit("rust/aone_host/src/mcp_config_store.rs", "pub fn load(data_dir: &Path) -> McpConfig {\n", '''pub fn load(data_dir: &Path) -> McpConfig {
    // The desktop app switches MCP off (owner's choice). The user's file stays untouched.
    if std::env::var_os("AONE_MCP").is_some_and(|value| value == "off") {
        return McpConfig::default();
    }
''')
edit("ui/src-tauri/src/main.rs", "fn run() -> Result<i32, Box<dyn std::error::Error>> {\n", '''fn run() -> Result<i32, Box<dyn std::error::Error>> {
    // MCP is switched off for now; delete this line to bring it back.
    std::env::set_var("AONE_MCP", "off");
''')
