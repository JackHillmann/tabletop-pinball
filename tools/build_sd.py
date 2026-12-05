"""Build the DFPlayer microSD folder from the collected sounds.

    python tools/build_sd.py            your own machine: private/ wins over found/   -> sounds/sd_card/mp3/
    python tools/build_sd.py --public   shareable pack: found/ only                    -> sounds/sd_card_public/mp3/

Copy the whole `mp3` folder to the root of BOTH microSD cards (FAT32): the firmware picks which of the two DFPlayers
(effects or music) plays each number (firmware/pinball/config.h SND_MUSIC), so both cards carry every file.

For each event id (sounds/README.md) it takes the first match of: <id>_*_trimmed, then <id>_*, from private/ then
found/ (found/ only with --public). An event with no collected sound falls back to the synth placeholder in
sounds/mp3/ (tools/make_sounds.py), or stays silent if there isn't one. Files keep their format (DFPlayer plays MP3 and
WAV) unless ffmpeg is on the PATH: then every file is loudness-normalised to LOUDNESS LUFS and written as MP3, so a quiet
clip doesn't play 20-30 dB under a loud one (2026-12-04: the attract bells were barely audible next to the siren).
sounds/sd_card/ holds copyrighted clips: it is in .gitignore, never publish it.
"""
import os, shutil, subprocess, sys, json, html

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sounds")

# event id -> DFPlayer file number (= the firmware's Snd enum, config.h). Events the firmware never plays are left out
# (flipper, slings, pops: mechanical sound only; disc and high_score have numbers but nothing plays them yet).
SLOT = {
    "game_start": 1, "launch": 2, "target": 5, "lane": 6, "spinner": 7, "isu_done": 8, "ball_saved": 9, "drain": 10,
    "game_over": 11, "saucer_in": 12, "saucer_out": 13, "ramp": 14, "mode_ready": 15, "multiball": 16, "jackpot": 17,
    "champions": 18, "tilt_warn": 19, "power_on": 20, "attract": 21, "save_ending": 22, "ball_feed": 23,
    "last_ball": 24, "mode_end": 25, "cy_done": 26, "mb_release": 27, "tilt": 28, "disc": 29, "high_score": 30,
}
LOUDNESS = -14     # LUFS target for every file (ffmpeg loudnorm); the firmware volumes set the overall level
FFMPEG = shutil.which("ffmpeg")
IDS = sorted(SLOT, key=len, reverse=True)       # longest first: "tilt_warn_x" must not count as "tilt"

def event_of(name):
    base = os.path.splitext(name)[0]
    for i in IDS:
        if base == i or base.startswith(i + "_"): return i
    return None

def pick(folder, ev):
    if not os.path.isdir(folder): return None
    files = sorted(f for f in os.listdir(folder) if event_of(f) == ev)
    trimmed = [f for f in files if os.path.splitext(f)[0].endswith("_trimmed")]
    return os.path.join(folder, (trimmed or files)[0]) if files else None

def main():
    public = "--public" in sys.argv
    out = os.path.join(ROOT, "sd_card_public" if public else "sd_card", "mp3")
    if os.path.isdir(out): shutil.rmtree(out)
    os.makedirs(out)
    picked = []
    srcs = [os.path.join(ROOT, "found")] if public else [os.path.join(ROOT, "private"), os.path.join(ROOT, "found")]
    for ev, n in sorted(SLOT.items(), key=lambda kv: kv[1]):
        src = next((p for p in (pick(s, ev) for s in srcs) if p), None)
        how = "collected"
        if not src:
            ph = [f for f in os.listdir(os.path.join(ROOT, "mp3")) if os.path.splitext(f)[0] == "%04d" % n]
            src = os.path.join(ROOT, "mp3", ph[0]) if ph else None
            how = "placeholder"
        if not src:
            print("%04d  %-11s silent (nothing collected, no placeholder)" % (n, ev)); continue
        if FFMPEG:
            dst = os.path.join(out, "%04d.mp3" % n)
            subprocess.run([FFMPEG, "-v", "error", "-y", "-i", src, "-af", "loudnorm=I=%d:TP=-1.0:LRA=11" % LOUDNESS,
                            "-ar", "44100", "-ac", "2", "-b:a", "192k", dst], check=True)
        else:
            dst = os.path.join(out, "%04d%s" % (n, os.path.splitext(src)[1].lower()))
            shutil.copyfile(src, dst)
        print("%04d  %-11s %-11s %s" % (n, ev, how, os.path.relpath(src, ROOT)))
        picked.append((n, ev, how, os.path.relpath(src, ROOT).replace("\\", "/"), os.path.basename(dst)))
    print("->", os.path.normpath(out))
    write_player(os.path.dirname(out), picked)

NAMES = {   # event id -> (name, when it plays); same wording as the sound plan page
    "power_on": ("Power on", "Machine switched on"), "attract": ("Attract mode", "Waiting for a player, every minute or so"),
    "game_start": ("Game start", "START pressed"), "ball_feed": ("Ball fed to the plunger", "Trough kicks a ball to the shooter lane"),
    "launch": ("Ball launched", "Ball leaves the shooter lane"), "save_ending": ("Ball save running out", "Last 3 s of the ball save"),
    "ball_saved": ("Ball saved", "Drained during the ball save"), "drain": ("Ball drained", "Ball down the drain"),
    "last_ball": ("Last ball starts", "Ball 3 fed"), "game_over": ("Game over", "Ball 3 drains"),
    "high_score": ("New high score", "Game ends above the best score"), "target": ("Standup target C / Y", "C or Y target hit"),
    "lane": ("Top lane I / S / U", "Ball through a top lane"), "spinner": ("Spinner", "Every spin of the spinner"),
    "ramp": ("Ramp made", "Ball all the way up the ramp"), "saucer_in": ("Ball lands in the saucer", "Ball settles in the saucer"),
    "saucer_out": ("Saucer kicks the ball out", "Saucer kick-out"), "disc": ("Spinning disc spinning", "Disc spins"),
    "isu_done": ("I-S-U complete", "All 3 top lanes lit"), "cy_done": ("C-Y complete", "Both targets lit"),
    "mode_ready": ("Multiball ready", "I-S-U and C-Y both done"), "multiball": ("Multiball starts", "Ball in the lit saucer"),
    "mb_release": ("Saucer lets go (multiball)", "Held ball kicked out in multiball"), "jackpot": ("Ramp jackpot", "Ramp made in multiball"),
    "mode_end": ("Multiball ends", "The 30 s run out"), "champions": ("CHAMPION BONUS", "Every 3rd multiball finished"),
    "tilt_warn": ("Tilt warning", "Tilt bob touches once"), "tilt": ("Tilt", "Tilt bob touches a 2nd time"),
}

def write_player(folder, picked):
    """player.html next to mp3/: every picked sound with a play button, plus play-all. Local only (gitignored)."""
    rows = [dict(n=n, ev=ev, how=how, src=src, file=f, name=NAMES.get(ev, (ev, ""))[0], when=NAMES.get(ev, ("", ""))[1])
            for n, ev, how, src, f in picked]
    page = PLAYER.replace("__ROWS__", json.dumps(rows))
    open(os.path.join(folder, "player.html"), "w", encoding="utf-8").write(page)
    print("->", os.path.normpath(os.path.join(folder, "player.html")))

PLAYER = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pinball sounds on the SD card</title>
<style>
:root{--bg:#f7f3ee;--card:#fffdfa;--ink:#241a1c;--muted:#6d5f60;--line:#e3d8d0;--red:#a6192e;--gold:#f1be48}
@media (prefers-color-scheme:dark){:root{--bg:#171213;--card:#211a1b;--ink:#f3eae6;--muted:#b3a3a2;--line:#3a2e2f;--red:#e2475c}}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 system-ui,"Segoe UI",sans-serif}
header{background:#a6192e;color:#fff6e6;border-bottom:6px solid var(--gold);padding:22px 16px}
header h1{margin:0;font:900 34px/1 "Arial Narrow",Impact,sans-serif;text-transform:uppercase}
header p{margin:6px 0 0;opacity:.9}
.wrap{max-width:860px;margin:0 auto;padding:0 16px}
.bar{display:flex;gap:10px;flex-wrap:wrap;align-items:center;padding:16px 0}
button{font:600 14px system-ui,sans-serif;border:1px solid var(--red);color:var(--red);background:transparent;border-radius:6px;padding:7px 14px;cursor:pointer}
button.main{background:var(--red);color:#fff}
button.on{background:var(--red);color:#fff}
label{display:flex;gap:6px;align-items:center;color:var(--muted)}
#now{color:var(--muted);font-variant-numeric:tabular-nums}
ol{list-style:none;margin:0 0 40px;padding:0;display:grid;gap:8px}
li{display:grid;grid-template-columns:auto 52px 1fr auto;gap:12px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px}
li.playing{border-color:var(--red);box-shadow:0 0 0 2px var(--red) inset}
li input{width:18px;height:18px;accent-color:var(--red)}
.num{font:600 13px ui-monospace,Consolas,monospace;color:var(--muted)}
.name{font-weight:600}.meta{color:var(--muted);font-size:13px}.meta code{font:12px ui-monospace,Consolas,monospace}
</style></head><body>
<header><div class="wrap"><h1>Sounds on the SD card</h1><p>Every sound picked for the game, by DFPlayer file number. Tick or untick, then Play selected.</p></div></header>
<main class="wrap">
<div class="bar"><button class="main" id="all">&#9654; Play selected</button><button id="stop">&#9632; Stop</button>
<button id="tick">Select all</button><button id="untick">Select none</button>
<label><input type="checkbox" id="gap" checked> 1 s gap</label><span id="now"></span></div>
<ol id="list"></ol></main>
<script>
const ROWS = __ROWS__;
const list = document.getElementById("list"), now = document.getElementById("now");
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
ROWS.forEach((r, i) => {
  const li = document.createElement("li"); li.dataset.i = i;
  li.innerHTML = `<input type="checkbox" checked aria-label="Include ${esc(r.name)}"><span class="num">${String(r.n).padStart(4,"0")}</span>
  <div><div class="name">${esc(r.name)}</div><div class="meta">${esc(r.when)} &middot; <code>${esc(r.src)}</code>${r.how === "placeholder" ? " (placeholder beep)" : ""}</div></div>
  <button class="one">&#9654; play</button>`;
  list.appendChild(li);
});
let audio = null, queue = [], cur = null, timer = null;
function mark(i){ document.querySelectorAll("li").forEach(l => { const on = String(i) === l.dataset.i; l.classList.toggle("playing", on);
  const b = l.querySelector(".one"); b.classList.toggle("on", on); b.innerHTML = on ? "&#9632; stop" : "&#9654; play"; }); }
function stop(){ clearTimeout(timer); if (audio) { audio.pause(); audio = null; } queue = []; cur = null; mark(-1); now.textContent = ""; }
function play(i, then){
  if (audio) audio.pause();
  const r = ROWS[i]; cur = i; mark(i);
  audio = new Audio("mp3/" + r.file);
  audio.onended = () => { mark(-1); cur = null; if (then) then(); };
  audio.onerror = () => { now.textContent = "Can't play mp3/" + r.file; if (then) then(); };
  audio.play().catch(() => { if (then) then(); });
}
function next(){
  if (!queue.length) { now.textContent = "Done"; return; }
  const i = queue.shift(); now.textContent = (ROWS.length && `${ROWS[i].name} (${queue.length} left)`);
  play(i, () => { timer = setTimeout(next, document.getElementById("gap").checked ? 1000 : 0); });
}
document.getElementById("all").onclick = () => { stop();
  queue = [...document.querySelectorAll("li")].filter(l => l.querySelector("input").checked).map(l => +l.dataset.i); next(); };
document.getElementById("stop").onclick = stop;
document.getElementById("tick").onclick = () => document.querySelectorAll("li input").forEach(c => c.checked = true);
document.getElementById("untick").onclick = () => document.querySelectorAll("li input").forEach(c => c.checked = false);
list.addEventListener("click", ev => { const b = ev.target.closest(".one"); if (!b) return;
  const i = +b.closest("li").dataset.i; const was = cur === i; stop(); if (!was) { now.textContent = ROWS[i].name; play(i); } });
</script></body></html>"""

if __name__ == "__main__":
    main()
