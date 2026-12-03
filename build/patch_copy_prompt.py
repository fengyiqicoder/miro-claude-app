"""Miro AI Alt (apps/whiteboard): "Claude is off in someone else's shared copy" (2026-12-03).
No sources for this app, so this patches the shipped file in place. Idempotent (marker /*COPY_PROMPT_MIRO*/).
1. puts the current data/install-prompt.js between /*INSTALL_PROMPT*/ and /*END_INSTALL_PROMPT*/ (data/apply_install_prompt.py);
2. inside a Claude window (window.claude exists), every Claude entry that finds Claude off (sample null, or a call rejected
   with not_granted) opens window.AppStoreCopyPrompt.show() and says Share > Create a copy. In a plain browser the old
   wording stays. rate_limited and other errors are unchanged.
Usage: python3 patch_copy_prompt.py [path/to/apps/whiteboard/index.html]"""
import sys, pathlib, subprocess
REPO = pathlib.Path("$STORE_REPO")
APP = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "apps/whiteboard/index.html"
MARK = "/*COPY_PROMPT_MIRO*/"
# step 1: the shared block (idempotent on its own; the script reads the repo's data/install-prompt.js)
JS = (REPO / "data/install-prompt.js").read_text().strip()
s = APP.read_text()
A, B = "/*INSTALL_PROMPT*/", "/*END_INSTALL_PROMPT*/"
if A not in s: sys.exit("PATCH REFUSED: no INSTALL_PROMPT block")
s = s[:s.index(A)] + JS + s[s.index(B) + len(B):]
def rep(a, b):
    global s
    n = s.count(a)
    if n != 1: sys.exit(f"PATCH REFUSED: expected 1 match, found {n}: {a[:90]}")
    s = s.replace(a, b)
if MARK not in s:
    CM = 'T("Claude is switched off in this shared copy. Click Share at the top right, then Create a copy. Ask Claude works in your own copy.","这是别人分享的副本，里面的 Claude 是关着的。点右上角的「分享」，再选「创建副本」，在你自己的副本里就能用 Ask Claude。")'
    rep('const errText=e=>ERR[e&&e.code]||"Something went wrong. Try again.";',
        MARK + '/* Claude off inside a Claude window = someone else\'s shared copy: open the "make a copy" dialog and say how */\n'
        'const copyMsg=()=>' + CM + ';\n'
        'function noClaude(old){if(!window.claude)return old;window.AppStoreCopyPrompt&&AppStoreCopyPrompt.show();return copyMsg()}\n'
        'const errText=e=>(e&&e.code==="not_granted"&&window.claude?noClaude():ERR[e&&e.code])||"Something went wrong. Try again.";')
    # panel opened while Claude is off: status line only (no dialog for just opening the panel)
    rep('if(!sample){aiStatus(T("Claude needs the Claude app. Open this app there to draw and explain with Claude.","需要 Claude：请在 Claude 应用中打开本应用，才能用 Claude 画图和讲解。"),true)}',
        'if(!sample){aiStatus(window.claude?copyMsg():T("Claude needs the Claude app. Open this app there to draw and explain with Claude.","需要 Claude：请在 Claude 应用中打开本应用，才能用 Claude 画图和讲解。"),true)}')
    rep('  if(!sample){showAI("create");return}\n', '  if(!sample){showAI("create");noClaude();return}\n')
    rep('if(!sample){showAI("explain");$("aiSt2").textContent=T("Claude needs the Claude app.","需要 Claude 应用。");return}',
        'if(!sample){showAI("explain");$("aiSt2").textContent=noClaude(T("Claude needs the Claude app.","需要 Claude 应用。"));return}')
    rep('if(!sample){toast("Claude needs the Claude app. Open this app there, or start from a template.");return}',
        'if(!sample){toast(noClaude("Claude needs the Claude app. Open this app there, or start from a template."));return}')
    rep('if(!sample){addMsg("a err",T("Claude isn\'t available here. Open this app in the Claude app to use Ask Claude. Everything on the toolbar and in the menus works without it.","这里用不了 Claude。请在 Claude 应用里打开本应用再使用“问 Claude”。工具栏和菜单里的功能不受影响。"));return}',
        'if(!sample){addMsg("a err",noClaude(T("Claude isn\'t available here. Open this app in the Claude app to use Ask Claude. Everything on the toolbar and in the menus works without it.","这里用不了 Claude。请在 Claude 应用里打开本应用再使用“问 Claude”。工具栏和菜单里的功能不受影响。")));return}')
APP.write_text(s)
for k in ("DOCK_ART", "INSTALL_PROMPT", 'st!=="installed"', MARK):
    if k not in s: sys.exit("PATCH REFUSED: " + k + " missing")
# syntax check of every inline script
r = subprocess.run(["node", "-e", r'''const s=require("fs").readFileSync(process.argv[1],"utf8");const re=/<script(?![^>]*type="application\/json")[^>]*>([\s\S]*?)<\/script>/g;let m,i=0,bad=0;
while((m=re.exec(s))){i++;try{new Function(m[1])}catch(e){bad++;console.log("ERR script",i,e.message)}}console.log("scripts",i,"bad",bad);process.exit(bad?1:0)''', str(APP)], capture_output=True, text=True)
print(r.stdout.strip()); sys.exit(r.returncode)
