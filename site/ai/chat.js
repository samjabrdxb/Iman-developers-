/* "Ask AI" button for a project page.
   Include with: <script src="../ai/chat.js" data-project="15-cascade" data-name="15 Cascade" data-color="#1597a5" defer></script>
   Answers come from the Cloudflare Worker (ai-worker/worker.js). The button shows on projects listed in LIVE, or on any project page opened with ?ai=1. */
(function () {
  var WORKER = "https://iman-ai.8hn948ts9j.workers.dev";
  // Projects where the button is live for everyone (Sam turned on 113 on 22 Dec 2026).
  var LIVE = ["113-residences"];
  var me = document.currentScript;
  if (!me) return;
  // Other projects: private preview for Sam only, by adding ?ai=1 to the page link.
  var AI_URL = (LIVE.indexOf(me.dataset.project) >= 0 || /[?&]ai=1\b/.test(location.search)) ? WORKER : "";
  if (!AI_URL) return;
  var project = me.dataset.project, name = me.dataset.name || "this project", color = me.dataset.color || "#141414";
  var WA = "971501752771";
  var history = [];
  var MAX_Q = 5;
  function showLimit() { bubble("a", "You've reached today's limit of 5 questions. For more details, please WhatsApp Sam."); bubble("a", "وصلت للحد اليومي (5 أسئلة). لمعلومات أكتر تواصل مع سام على واتساب."); }
  var dayKey = "iman-ai-" + new Date().toISOString().slice(0, 10);
  function usedToday() { try { return parseInt(localStorage.getItem(dayKey), 10) || 0; } catch (e) { return 0; } }
  function countOne() { try { localStorage.setItem(dayKey, String(usedToday() + 1)); } catch (e) {} }
  var ar = /[\u0600-\u06FF]/;

  var css = document.createElement("style");
  css.textContent =
    ".aib{position:fixed;right:16px;bottom:16px;z-index:50;border:0;border-radius:99px;padding:12px 18px;background:" + color + ";color:#fff;font:700 15px Figtree,system-ui,sans-serif;box-shadow:0 6px 20px rgba(0,0,0,.18);cursor:pointer;display:flex;gap:8px;align-items:center}" +
    ".aib svg{width:18px;height:18px}" +
    ".aip{position:fixed;right:16px;bottom:16px;z-index:51;width:min(400px,calc(100vw - 32px));height:min(600px,calc(100vh - 32px));background:#fff;color:#141414;border:1px solid #ececec;border-top:3px solid " + color + ";border-radius:16px;box-shadow:0 12px 40px rgba(0,0,0,.2);display:none;flex-direction:column;overflow:hidden;font:15px/1.5 Figtree,system-ui,sans-serif}" +
    ".aip.open{display:flex}.aih{display:flex;align-items:center;justify-content:space-between;padding:12px 14px;border-bottom:1px solid #ececec}" +
    ".aih b{font-size:16px}.aih small{display:block;color:#767676;font-size:12px}.aih button{border:0;background:#f7f7f7;border-radius:99px;width:32px;height:32px;font-size:18px;cursor:pointer}" +
    ".aim{flex:1;overflow-y:auto;padding:12px 14px;display:flex;flex-direction:column;gap:8px}" +
    ".aim .q,.aim .a{max-width:88%;padding:8px 12px;border-radius:14px;white-space:pre-wrap;word-wrap:break-word}" +
    ".aim .q{align-self:flex-end;background:" + color + ";color:#fff;border-bottom-right-radius:4px}" +
    ".aim .a{align-self:flex-start;background:#f7f7f7;border-bottom-left-radius:4px}.aim .a.wait{color:#767676}" +
    ".aim [dir=rtl]{text-align:right}" +
    ".ais{display:flex;flex-wrap:wrap;gap:6px}.ais button{border:1px solid #ececec;background:#fff;border-radius:99px;padding:6px 10px;font:inherit;font-size:13px;cursor:pointer}" +
    ".aif{display:flex;gap:8px;padding:10px;border-top:1px solid #ececec}.aif input{flex:1;min-width:0;border:1px solid #ececec;border-radius:99px;padding:10px 14px;font:inherit;font-size:16px}" +
    ".aif button{border:0;border-radius:99px;padding:0 16px;background:" + color + ";color:#fff;font:700 14px Figtree,system-ui,sans-serif;cursor:pointer}" +
    ".aif button:disabled{opacity:.5}.ain{font-size:11.5px;color:#767676;padding:0 14px 10px}.ain a{color:inherit}";
  document.head.appendChild(css);

  var btn = document.createElement("button");
  btn.type = "button"; btn.className = "aib";
  btn.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/></svg><span>Ask about the project</span>';

  var panel = document.createElement("div");
  panel.className = "aip"; panel.setAttribute("role", "dialog"); panel.setAttribute("aria-label", "Ask AI about " + name);
  panel.innerHTML = '<div class="aih"><div><b></b><small>Answers from IMAN\'s latest list · confirm with Sam</small></div><button type="button" aria-label="Close">×</button></div>' +
    '<div class="aim"></div><form class="aif"><input placeholder="Ask about prices, units, payment…" maxlength="1500" aria-label="Your question"><button>Send</button></form>' +
    '<div class="ain">AI can make mistakes. Prices and availability are confirmed at booking. <a target="_blank" rel="noopener">WhatsApp Sam</a></div>';
  panel.querySelector(".aih b").textContent = "Ask AI · " + name;
  panel.querySelector(".ain a").href = "https://wa.me/" + WA + "?text=" + encodeURIComponent("Hi Sam, I have a question about " + name + ".");
  var box = panel.querySelector(".aim"), form = panel.querySelector("form"), input = form.querySelector("input"), send = form.querySelector("button");

  function bubble(cls, text) {
    var d = document.createElement("div");
    d.className = cls; d.textContent = text;
    if (ar.test(text)) d.dir = "rtl";
    box.appendChild(d); box.scrollTop = box.scrollHeight;
    return d;
  }
  bubble("a", "Hi! Ask me anything about " + name + ": available units, prices after discount, payment plans or commission.");
  bubble("a", "مرحبا! فيك تسألني بالعربي كمان.");
  var sug = document.createElement("div");
  sug.className = "ais";
  ["Why invest in " + name + "?", "What are the amenities?", "What's the cheapest unit?", "شو الوحدات المتاحة؟"].forEach(function (t) {
    var b = document.createElement("button"); b.type = "button"; b.textContent = t;
    b.onclick = function () { ask(t); };
    sug.appendChild(b);
  });
  box.appendChild(sug);

  function ask(q) {
    q = (q || "").trim();
    if (!q || send.disabled) return;
    if (sug.parentNode) sug.remove();
    if (usedToday() >= MAX_Q) { showLimit(); input.value = ""; input.disabled = send.disabled = true; return; }
    bubble("q", q);
    history.push({ role: "user", content: q });
    var wait = bubble("a wait", "…");
    send.disabled = true; input.value = "";
    fetch(AI_URL, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ project: project, messages: history }) })
      .then(function (r) { return r.json().catch(function () { return {}; }); })
      .then(function (j) {
        var t = j.text || j.error || "Something went wrong. Please ask Sam on WhatsApp.";
        wait.className = "a"; wait.textContent = t; if (ar.test(t)) wait.dir = "rtl";
        if (j.text) { history.push({ role: "assistant", content: j.text }); countOne(); } else history.pop();
        if (j.limit) { try { localStorage.setItem(dayKey, String(MAX_Q)); } catch (e) {} }
      })
      .catch(function () { wait.className = "a"; wait.textContent = "No connection. Please try again."; history.pop(); })
      .then(function () { var done = usedToday() >= MAX_Q; if (done && !input.disabled) showLimit(); send.disabled = input.disabled = done; box.scrollTop = box.scrollHeight; input.focus(); });
  }
  form.addEventListener("submit", function (e) { e.preventDefault(); ask(input.value); });
  btn.onclick = function () {
    panel.classList.add("open"); btn.style.display = "none";
    if (usedToday() >= MAX_Q && !input.disabled) { showLimit(); input.disabled = send.disabled = true; } else input.focus();
  };
  panel.querySelector(".aih button").onclick = function () { panel.classList.remove("open"); btn.style.display = ""; };
  document.body.appendChild(btn); document.body.appendChild(panel);
})();
