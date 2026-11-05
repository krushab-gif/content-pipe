"""A tiny stand-in for the Irys sign-in flow, for testing the real browser code.

It mimics what the public sign-in page shows: an email step with a Continue
button, then whatever `mode` says comes next:

    password  password field + Sign in button (rejects wrong passwords)
    otp       "check your email" with a code box (cannot be automated)
    captcha   a reCAPTCHA iframe
    sso       redirect to a different host
    broken    a password field that is disabled, so typing into it times out
    late      like password, but the page resets the email field once after it was typed (late hydration)
"""

from __future__ import annotations

import socket
import threading
import time

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse

EMAIL = "demo@example.test"
PASSWORD = "correct-horse-battery"

LOGIN_PAGE = """<!doctype html>
<html><head><title>Irys, Legal AI</title></head>
<body>
<main>
  <h1>Sign in to your Irys workspace</h1>
  <div id="step-email">
    <label for="email">Email *</label>
    <input id="email" name="email" type="email">
    <button id="continue" type="button" disabled>Continue</button>
    <p>Or Continue With</p>
    <button type="button">Google</button>
    <button type="button">SSO</button>
  </div>
  <div id="step-next" hidden></div>
</main>
<script>
const MODE = "__MODE__";
const emailBox = document.getElementById("email");
let busy = false, firstInput = true;
const sync = () => { document.getElementById("continue").disabled = busy || !emailBox.value; };
emailBox.addEventListener("input", () => {
  if (MODE === "late" && firstInput) {  // late hydration: the first typed value is wiped, Continue stays disabled
    firstInput = false;
    busy = true;
    setTimeout(() => { emailBox.value = ""; sync(); }, 300);
    setTimeout(() => { busy = false; sync(); }, 1000);
  }
  sync();
});
const SSO_URL = "__SSO_URL__";
document.getElementById("continue").addEventListener("click", () => {
  const email = document.getElementById("email").value;
  setTimeout(() => {
    const box = document.getElementById("step-next");
    if (MODE === "sso") { location.href = SSO_URL; return; }
    document.getElementById("step-email").hidden = true;
    box.hidden = false;
    if (MODE === "otp") {
      box.innerHTML = "<p>Check your email. We've sent you a 6-digit sign-in code.</p><input aria-label='Code'>";
    } else if (MODE === "captcha") {
      box.innerHTML = "<iframe title='reCAPTCHA' src='https://www.google.com/recaptcha/api2/anchor' width='300' height='80'></iframe>";
    } else {
      const disabled = MODE === "broken" ? "disabled" : "";
      box.innerHTML = "<label for='password'>Password</label>" +
        "<input id='password' type='password' " + disabled + ">" +
        "<button id='signin' type='button'>Sign in</button>" +
        "<p id='err' role='alert'></p>";
      document.getElementById("signin").addEventListener("click", async () => {
        const password = document.getElementById("password").value;
        const r = await fetch("/api/login", {method: "POST", headers: {"Content-Type": "application/json"},
                                             body: JSON.stringify({email, password})});
        if (r.ok) { location.href = "/"; }
        else { document.getElementById("err").textContent = "Invalid email or password"; }
      });
    }
  }, 150);
});
</script>
</body></html>"""

HOME_PAGE = """<!doctype html>
<html><head><title>Workspace</title></head>
<body>
  <header><span>Irys</span> <span data-testid="user-email">__EMAIL__</span></header>
  <aside style="position:absolute;left:0;top:40px;width:260px;height:800px;overflow-y:auto">__SIDEBAR__</aside>
  <main style="position:absolute;left:300px;top:40px;width:1100px;height:820px;overflow-y:auto">
    <div style="height:1400px">
    <h1>Workbench</h1><p>Matters</p><p>Research</p>
    <button id="attach" type="button" style="position:absolute;left:100px;top:300px;width:80px;height:40px">Attach</button>
    <input id="files" type="file" multiple hidden>
    <textarea id="prompt" style="position:absolute;left:200px;top:300px;width:400px;height:80px"></textarea>
    <button id="send" type="button" style="position:absolute;left:620px;top:300px;width:80px;height:40px">Send</button>
    <div id="out" style="position:absolute;left:100px;top:420px"></div>
    <!-- the composer the scripted path uses (observed on the real Workbench, 2026-10-21) -->
    <div style="position:absolute;left:100px;top:470px">
      <button type="button" data-role="attachments-button">Attach files</button>
      <button type="button" id="mode-quick">Quick</button>
      <button type="button" id="mode-standard" class="text-white">Standard</button>
      <button type="button" id="mode-thorough">Thorough</button>
      <span id="chips"></span>
    </div>
    <div role="dialog" id="dialog" hidden style="position:absolute;left:400px;top:470px;background:#fff;border:1px solid #999;padding:8px">
      <button type="button" id="dialog-trigger">Upload</button> <button type="button">Browse</button>
      <input type="file" multiple id="dialog-files">
      <ul id="dialog-names"></ul>
      <button type="button" id="dialog-upload">Upload</button>
    </div>
    <div style="position:absolute;left:100px;top:600px;width:900px">
      <div data-role="user" data-message-id="m1" style="content-visibility:auto;height:0;overflow:hidden"><p>First prompt about liability</p></div>
      <div data-role="assistant" data-message-id="m2" style="content-visibility:auto;height:0;overflow:hidden"><p>Reasoning complete</p><p>Worked through 2 tasks.</p><p>1:57</p><p>Older answer: clause 9 is missing a cap.</p><p>The agreement has no limitation of liability clause, so liability is uncapped.</p></div>
      <div data-role="assistant" data-message-id="m3" id="live"></div>
    </div>
    </div>
  </main>
<script>
document.querySelector("[data-role=attachments-button]").addEventListener("click", () => { document.getElementById("dialog").hidden = false; });
document.getElementById("dialog-files").addEventListener("change", (e) => {
  document.getElementById("dialog-names").innerHTML = [...e.target.files].map(f => "<li>" + f.name + "</li>").join("");
});
document.getElementById("dialog-upload").addEventListener("click", () => {
  const names = [...document.getElementById("dialog-files").files].map(f => f.name);
  // The real Workbench shortens long names to 17 characters + "..." in the chips above the prompt box.
  document.getElementById("chips").textContent = names.map(n => n.length > 17 ? n.slice(0, 17) + "..." : n).join(" ");
  document.getElementById("dialog").hidden = true;
});
for (const id of ["mode-quick", "mode-standard", "mode-thorough"]) {
  document.getElementById(id).addEventListener("click", () => {
    for (const other of ["mode-quick", "mode-standard", "mode-thorough"]) document.getElementById(other).classList.remove("text-white");
    document.getElementById(id).classList.add("text-white");
  });
}
document.getElementById("prompt").addEventListener("keydown", (e) => {
  if (e.key !== "Enter" || e.shiftKey) return;
  e.preventDefault();
  const q = document.getElementById("prompt").value;
  const n = document.getElementById("dialog-files").files.length;
  location.href = "/chat/" + Math.random().toString(16).slice(2, 10) + "?q=" + encodeURIComponent(q) + "&n=" + n;
});
document.getElementById("attach").addEventListener("click", () => document.getElementById("files").click());
document.getElementById("send").addEventListener("click", () => {
  const n = document.getElementById("files").files.length;
  const q = document.getElementById("prompt").value;
  document.getElementById("out").textContent = "Reviewed " + n + " file(s) for: " + q;
  const live = document.getElementById("live");
  live.innerHTML = "<p>Tracing the authorities</p>";
  setTimeout(() => { live.innerHTML = "<p>Reasoning complete</p><p>Worked through 1 task.</p><p>0:42</p><p>Reviewed " + n + " file(s) for: " + q + "</p>"; }, 1500);
});
</script>
</body></html>"""


CHAT_PAGE = """<!doctype html>
<html><head><title>Chat</title></head>
<body>
  <header><span>Irys</span> <span data-testid="user-email">__EMAIL__</span></header>
  <main style="position:absolute;left:300px;top:40px;width:1100px;height:820px;overflow-y:auto">
    <div id="messages" style="width:900px"></div>
    <textarea id="prompt" style="width:400px;height:80px"></textarea>
    <button type="button" aria-label="Click to enter prompt and send">Send</button>
    <p>Sources (2)</p>
  </main>
<script>
const params = new URLSearchParams(location.search);
let counter = 0;
const messages = document.getElementById("messages");
function add(role, html) {
  counter += 1;
  const el = document.createElement("div");
  el.dataset.role = role; el.dataset.messageId = "m" + counter;
  el.innerHTML = html;
  messages.appendChild(el);
  return el;
}
function answer(text, delayMs) {
  const live = add("assistant", "<p>Tracing the authorities</p>");
  setTimeout(() => {
    live.innerHTML = "<p>Reasoning complete</p><p>Worked through 1 task.</p><p>0:42</p><p>" + text + "</p>";
  }, delayMs);
}
add("user", "<p>" + (params.get("q") || "") + "</p>");
answer("Reviewed " + (params.get("n") || "0") + " file(s) for: " + (params.get("q") || "") +
       ". The agreement has no limitation of liability clause, so liability is uncapped.", 1500);
document.getElementById("prompt").addEventListener("keydown", (e) => {
  if (e.key !== "Enter" || e.shiftKey) return;
  e.preventDefault();
  const q = document.getElementById("prompt").value;
  document.getElementById("prompt").value = "";
  add("user", "<p>" + q + "</p>");
  answer("Follow-up answer: clause 9 (termination) allows either party to end on 30 days' notice. " + q, 1000);
});
</script>
</body></html>"""


def create_mock_app(mode: str = "password", sso_url: str = "") -> FastAPI:
    app = FastAPI()

    @app.get("/login", response_class=HTMLResponse)
    def login():
        return LOGIN_PAGE.replace("__MODE__", mode).replace("__SSO_URL__", sso_url)

    @app.get("/sso", response_class=HTMLResponse)
    def sso():
        return "<title>Other identity provider</title><h1>Sign in with your company</h1>"

    @app.post("/api/login")
    async def api_login(request: Request):
        data = await request.json()
        if data.get("email") == EMAIL and data.get("password") == PASSWORD:
            response = JSONResponse({"ok": True})
            response.set_cookie("session", "ok")
            return response
        return JSONResponse({"ok": False}, status_code=401)

    @app.get("/signup", response_class=HTMLResponse)
    def signup(request: Request):
        if request.cookies.get("session") == "ok":  # like the real app, a signed-in visitor is sent to the workspace
            return RedirectResponse("/")
        return "<title>Sign up</title><h1>Start your 7-day free trial</h1><input aria-label='Email'>"

    @app.get("/chat/{chat_id}", response_class=HTMLResponse)
    def chat(chat_id: str, request: Request):
        if request.cookies.get("session") != "ok":
            return RedirectResponse("/login?returnUrl=%2F")
        return CHAT_PAGE.replace("__EMAIL__", EMAIL)

    @app.get("/", response_class=HTMLResponse)
    def home(request: Request):
        if request.cookies.get("session") != "ok":
            return RedirectResponse("/login?returnUrl=%2F")
        return HOME_PAGE.replace("__EMAIL__", EMAIL).replace("__SIDEBAR__", "<p>Old conversation title</p>" * 2000)

    return app


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class MockServer:
    def __init__(self, mode: str = "password"):
        self.port = free_port()
        self.url = f"http://127.0.0.1:{self.port}/"
        # `localhost` and `127.0.0.1` are different hosts to the browser, which is
        # exactly what the SSO redirect test needs.
        sso_url = f"http://localhost:{self.port}/sso"
        config = uvicorn.Config(
            create_mock_app(mode, sso_url), host="127.0.0.1", port=self.port, log_level="warning"
        )
        self.server = uvicorn.Server(config)
        self.thread = threading.Thread(target=self.server.run, daemon=True)

    def __enter__(self) -> "MockServer":
        self.thread.start()
        deadline = time.time() + 10
        while not self.server.started and time.time() < deadline:
            time.sleep(0.05)
        assert self.server.started, "mock server did not start"
        return self

    def __exit__(self, *_exc) -> None:
        self.server.should_exit = True
        self.thread.join(timeout=5)
