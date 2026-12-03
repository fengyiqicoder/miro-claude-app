/* AskEntry v1 (2026-12-03): the one Ask Claude entry, identical in every app (apps/ASK_ATTACH.md part 2).
   AskEntry.ICON (alias SPARKLE): the shared chat-bubble-with-three-dots SVG (owner's pick, apps/ASK_ATTACH.md). AskEntry.COLORS: the clay values (also in ask-entry.css).
   AskEntry.button({label, tip, onClick}) -> <button class="ask-entry">; set open state with AskEntry.setOpen(btn, bool). */
(function(){if(window.AskEntry)return;
const ICON='<svg class="ask-entry-ic" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true" focusable="false"><path fill-rule="evenodd" clip-rule="evenodd" d="M5 4.5h14a3 3 0 0 1 3 3v7a3 3 0 0 1-3 3h-6.2L8 21.2V17.5H5a3 3 0 0 1-3-3v-7a3 3 0 0 1 3-3zM6.5 11a1.5 1.5 0 1 0 3 0a1.5 1.5 0 1 0-3 0zM10.5 11a1.5 1.5 0 1 0 3 0a1.5 1.5 0 1 0-3 0zM14.5 11a1.5 1.5 0 1 0 3 0a1.5 1.5 0 1 0-3 0z" fill="currentColor"/></svg>';
/* the owner replaced the sparkle with this chat bubble (2026-12-03); SPARKLE is kept as an alias so existing code keeps working */
const SPARKLE=ICON;
const COLORS={light:{fg:"#C2603F",bg:"rgba(217,119,87,.14)",hover:"rgba(217,119,87,.22)"},dark:{fg:"#F0A48A",bg:"rgba(217,119,87,.22)",hover:"rgba(217,119,87,.32)"},open:{bg:"#D97757",fg:"#FFFFFF"},send:"#D97757"};
function button(o){o=o||{};const b=document.createElement("button");b.type="button";b.className="ask-entry"+(o.className?" "+o.className:"");b.innerHTML=SPARKLE+'<span class="ask-entry-label"></span>';
  b.querySelector(".ask-entry-label").textContent=o.label||"Ask Claude";b.setAttribute("aria-label",o.label||"Ask Claude");if(o.tip)b.title=o.tip;b.setAttribute("aria-pressed","false");if(o.onClick)b.addEventListener("click",o.onClick);return b;}
function setOpen(b,on){if(!b)return;b.classList.toggle("is-open",!!on);b.setAttribute("aria-pressed",on?"true":"false");}
window.AskEntry={ICON,SPARKLE,COLORS,button,setOpen,version:1};})();
