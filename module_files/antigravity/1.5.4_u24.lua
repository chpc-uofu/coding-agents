-- -*- lua -*-

local version = "1.5.4_u24"


help([[
Antigravity CLI - Google's AI assistant for the terminal
Version 1.5.4 (Ubuntu 24 build, sandboxed with nono instead of bwrap)

Google's command-line interface for interacting with Gemini AI models,
supporting multi-turn conversations, file context, and tool use. Antigravity is the successor to
Gemini CLI. Gemini CLI was written in Typescript while Antigravity is written in Go. Use
"antigravity" to invoke the program. Note that this is different from the "agy" command for the
1.0.6 version.
]])

local host = (os.getenv("HOSTNAME") or ""):lower()
if mode() == "load" and host:find("redwood", 1, true) then
  LmodError("Antigravity is not available in the Protected Environment due to potential data leakage.")
end

local base = pathJoin("/uufs/chpc.utah.edu/sys/installdir/r8", myModuleName(), version)

prepend_path("PATH", pathJoin(base, "wrapper"))

whatis("Name         : antigravity")
whatis("Version      : 1.5.4")
whatis("Category     : AI Tools")
whatis("Description  : Google Antigravity CLI - AI assistant in the terminal (Ubuntu 24 build)")
whatis("URL          : https://github.com/google-gemini/gemini-cli")
whatis("Keywords     : ai, llm, gemini, antigravity, google, assistant")
