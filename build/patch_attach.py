"""Miro AI Alt (apps/whiteboard): add "attach files to Ask Claude" and the one Ask Claude entry (apps/ASK_ATTACH.md).
There are no sources for this app, so this patches the shipped file in place. Idempotent: a file that already carries the
marker is left alone (running it twice changes nothing). The pre-patch file is kept next to this script.
Usage: python3 patch_attach.py [path/to/apps/whiteboard/index.html]
Inputs (copies of the shared module, $S/ask-attach-shared): shared/ask-attach.js, shared/ask-attach.css, shared/ask-entry.js, shared/ask-entry.css."""
import sys, re, json, pathlib, subprocess, shutil
HERE = pathlib.Path(__file__).resolve().parent
REPO = pathlib.Path("$STORE_REPO")
APP = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "apps/whiteboard/index.html"
MARK = "/*ASK_ATTACH_MIRO*/"
s = APP.read_text()
if MARK in s:
    print("already patched, nothing to do"); sys.exit(0)
pre = HERE / "index.prepatch.html"
if not pre.exists(): shutil.copyfile(APP, pre)
SH = HERE / "shared"
js_mod = (SH / "ask-attach.js").read_text(); js_entry = (SH / "ask-entry.js").read_text()
css = (SH / "ask-attach.css").read_text() + (SH / "ask-entry.css").read_text()
def rep(a, b):
    global s
    n = s.count(a)
    if n != 1: sys.exit(f"PATCH REFUSED: expected 1 match, found {n}: {a[:90]}")
    s = s.replace(a, b)
# ---------- CSS ----------
css += r"""
/* Miro AI Alt adapter */
#ai{--aa-fg:var(--fg);--aa-muted:var(--muted);--aa-line:var(--line);--aa-chip:var(--chip);--aa-hover:var(--hover);--aa-accent:var(--ask-clay-solid);--aa-err:var(--danger);--aa-bg:var(--panel);--aa-mchip:rgba(127,127,127,.16);
  /* inside the panel everything that is Ask Claude's own is clay (ASK_ATTACH.md part 2, last bullet): the app accent is remapped here only */
  --accent:var(--ask-clay-solid);--accent-fg:#fff;--accent-soft:var(--ask-clay-bubble)}
#ai .hd b{color:var(--ask-clay-fg);display:inline-flex;align-items:center;gap:6px}#ai .hd b .ask-entry-ic{width:16px;height:16px}
#ai a{color:var(--ask-clay-fg)}
#chatComposer{display:flex;flex-direction:column;gap:6px;border-top:1px solid var(--line);padding-top:8px}
#chatComposer>.aa-chips{padding:0 10px}
#chatComposer #chatBox{border-top:0;padding-top:0}
#chatBox .aa-btn{align-self:center;height:30px;width:30px}
#chatSend.ask-clay-send{background:var(--ask-clay-solid)}
.msg.u .aa-msgchips{margin-top:6px}
#tr #aiBtn.ask-entry{margin-left:2px}
#aiBtn.ask-entry.on{background:var(--ask-clay-solid);color:#fff;filter:none}
@media (max-width:460px){#tr #aiBtn.ask-entry{width:28px;padding:0}#tr #aiBtn .ask-entry-label{display:none}}
.tcard:has(> #aiTool){display:none!important}
.cb.ai{color:var(--ask-clay-fg)}
"""
i = s.index("</style>"); s = s[:i] + css + s[i:]
# ---------- the shared icon for the other AI entry points (selection toolbar) ----------
m = re.search(r"ai:'<svg viewBox=\"0 0 24 24\" fill=\"currentColor\" aria-hidden=\"true\"><path d=\"M12 2\.5c[^']*'", s)
if not m: sys.exit("PATCH REFUSED: ICON.ai not found")
s = s[:m.start()] + "ai:'<svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><path fill-rule=\"evenodd\" clip-rule=\"evenodd\" d=\"M5 4.5h14a3 3 0 0 1 3 3v7a3 3 0 0 1-3 3h-6.2L8 21.2V17.5H5a3 3 0 0 1-3-3v-7a3 3 0 0 1 3-3zM6.5 11a1.5 1.5 0 1 0 3 0a1.5 1.5 0 1 0-3 0zM10.5 11a1.5 1.5 0 1 0 3 0a1.5 1.5 0 1 0-3 0zM14.5 11a1.5 1.5 0 1 0 3 0a1.5 1.5 0 1 0-3 0z\" fill=\"currentColor\"/></svg>'" + s[m.end():]
# ---------- send with attachments ----------
rep('function cmdEnter(){const q=$("chatIn").value;if(!q.trim())return;',
    'function cmdEnter(){const q=$("chatIn").value;if(!q.trim()){if(window.__att&&__att.count())chatSend("");return}')
rep('''async function chatSend(text,o={}){
  text=String(text||"").trim();if(!text||chatBusy)return;if(homeOpen()||presenting)return;
  if($("ai").hidden)showAI("ask");else aiTab("ask");chatHello();const hello=$("chatHello");if(hello)hello.remove();$("chatIn").value="";cmdRender();
  addMsg("u",text);''',
'''async function chatSend(text,o={}){
  text=String(text||"").trim();const withFiles=!!(window.__att&&__att.count());if(chatBusy||window.__attTaking)return;
  if(!text&&!(withFiles&&__att.sendable())){if(withFiles)toast(T("None of the attached files can be read. Remove them or attach other files.","附加的文件都读不了。请移除后换别的文件。"));return}if(homeOpen()||presenting)return;
  if($("ai").hidden)showAI("ask");else aiTab("ask");chatHello();const hello=$("chatHello");if(hello)hello.remove();$("chatIn").value="";cmdRender();
  let att=null;if(withFiles){window.__attTaking=true;try{att=await __att.take()}finally{window.__attTaking=false}}
  if(!text&&!(att&&att.count)){addMsg("a err",T("None of the attached files could be read, so nothing was sent.","附加的文件都没能读取，所以没有发送。"));return}
  if(!text)text=__att.defaultQuestion();
  {const um=addMsg("u",text);if(att&&att.count)um.append(__att.msgChips(att.names))}''')
rep('''...chatTurns.slice(-8),{role:"user",content:`${hint?hint+"\\n\\n":""}Request: ${text.slice(0,20000)}\\n\\n${boardDigest()}`}];''',
    '''...__attHist(chatTurns.slice(-8),att),{role:"user",content:`${hint?hint+"\\n\\n":""}${att&&att.block?att.block+"\\n\\n":""}Request: ${text.slice(0,20000)}\\n\\n${boardDigest()}`}];''')
rep('const r=await sample(turns,{tools,signal:ctl.signal,modelTier:"default",onText:',
    'const r=await sample(turns,{tools,signal:ctl.signal,modelTier:"default",...(att&&att.images.length?{images:att.images}:{}),onText:')
rep('''${hint?hint+"\\n\\n":""}Request: ${text.slice(0,20000)}

Selected ids:''', '''${hint?hint+"\\n\\n":""}${__attPrior(att)}${att&&att.block?att.block+"\\n\\n":""}Request: ${text.slice(0,20000)}

Selected ids:''')
rep('const r=await sample(prompt,{signal:ctl.signal,modelTier:"default",cache:false,onText:({text:tx})',
    'const r=await sample(prompt,{signal:ctl.signal,modelTier:"default",cache:false,...(att&&att.images.length?{images:att.images}:{}),onText:({text:tx})')
rep('chatTurns.push({role:"user",content:text.slice(0,4000)},',
    'chatTurns.push({role:"user",content:text.slice(0,4000),att:att&&att.count?att.historyBlock:""},')
# ---------- module + adapter, after every other script ----------
adapter = r"""
/* Miro AI Alt adapter: Ask Claude panel = #ai (Ask tab composer #chatBox), entry = #aiBtn at the right end of the top-right card */
function __attHist(turns,att){const fit=AskAttach.fitHistory(turns.map(t=>t.att||""),AskAttach.bytes(att&&att.block||""));return turns.map((t,i)=>({role:t.role,content:(fit[i]?fit[i]+"\n\n":"")+t.content}))}
function __attPrior(att){const prior=chatTurns.filter(t=>t.role==="user");const fit=AskAttach.fitHistory(prior.map(t=>t.att||""),AskAttach.bytes(att&&att.block||""));const out=prior.map((t,i)=>fit[i]?`(With the earlier request "${t.content.slice(0,200)}":)\n${fit[i]}`:"").filter(Boolean);return out.length?out.join("\n\n")+"\n\n":""}
(function(){if(!window.AskAttach||!document.getElementById("chatBox"))return;const tr=(en,zh)=>ZH?zh:en;
  const box=$("chatBox"),wrap=document.createElement("div");wrap.id="chatComposer";box.parentNode.insertBefore(wrap,box);
  window.__att=AskAttach.create({panel:()=>$("ai"),input:()=>$("chatIn"),sample:async()=>sample,t:tr,zh:()=>ZH,enabled:()=>!$("ai").hidden&&!presenting&&!homeOpen(),reveal:()=>aiTab("ask")});
  wrap.append(__att.chips(),box);box.insertBefore(__att.button(),$("chatSend"));$("chatSend").classList.add("ask-clay-send");
  const hd=document.querySelector("#ai .hd b");if(hd&&window.AskEntry&&!hd.querySelector("svg"))hd.insertAdjacentHTML("afterbegin",AskEntry.ICON);
  const b=$("aiBtn");if(b&&window.AskEntry){b.className="ask-entry"+(b.classList.contains("on")?" on":"");b.innerHTML=AskEntry.ICON+'<span class="ask-entry-label"></span>';b.querySelector(".ask-entry-label").textContent=tr("Ask Claude","问 Claude");
    b.setAttribute("aria-label",tr("Ask Claude","问 Claude"));b.title=tr("Ask Claude (Cmd+K)","问 Claude（Cmd+K）");const sync=()=>AskEntry.setOpen(b,!$("ai").hidden);new MutationObserver(sync).observe($("ai"),{attributes:true,attributeFilter:["hidden"]});sync();}
})();
"""
s = s.rstrip("\n") + "\n<script>\n" + MARK + "\n" + js_mod + "\n" + js_entry + "\n" + adapter + "</script>\n"
for k in ['DOCK_ART', 'INSTALL_PROMPT', MARK]:
    if k not in s: sys.exit("PATCH REFUSED: marker missing " + k)
APP.write_text(s)
# the shipped file still had the older install prompt (no 'st!=="installed"'): refresh it with the maintainer's step, as other apps' builds do
r = subprocess.run(["python3", "data/apply_install_prompt.py", "whiteboard"], cwd=REPO, capture_output=True, text=True); print(r.stdout.strip(), r.stderr.strip()[:300])
# zh dictionary: the module localises its own strings; these keys also go into the app dictionary
I = REPO / "data/i18n/whiteboard.json"; d = json.loads(I.read_text())
for en, zh in {"Attach files": "添加文件", "Attached files": "已添加的文件", "Remove": "移除", "Drop files for Claude to read": "松开，把文件交给 Claude 读",
               "Ask Claude (Cmd+K)": "问 Claude（Cmd+K）", "Summarize the attached files.": "总结一下附件里的文件。",
               "None of the attached files can be read. Remove them or attach other files.": "附加的文件都读不了。请移除后换别的文件。",
               "None of the attached files could be read, so nothing was sent.": "附加的文件都没能读取，所以没有发送。"}.items():
    d["dict"].setdefault(en, zh)
I.write_text(json.dumps(d, ensure_ascii=False, indent=1))
r = subprocess.run(["python3", "data/i18n/apply.py", "whiteboard"], cwd=REPO, capture_output=True, text=True); print(r.stdout.strip(), r.stderr.strip()[:500])
s2 = APP.read_text()
for k in ['DOCK_ART', 'INSTALL_PROMPT', 'st!=="installed"', MARK]:
    if k not in s2: sys.exit("AFTER i18n: marker missing " + k)
print("patched", APP, len(s2), "bytes")
