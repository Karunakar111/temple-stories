"""Scene timing from the measured recording (v1). Places every take, sets each scene's length
from the speech plus fixed gaps and action holds, writes timing-v1.json, timing-v1.md and a
voice-only reference track. No pictures are generated here."""
import json, subprocess, re, pathlib
EP = pathlib.Path(__file__).resolve().parents[3] / "episodes/ep-rajanna-annam"
REC = EP / "recording"
M = json.load(open(REC / "measure.json"))

def trimmed(take):
    m = M[take]; end = m["dur"]
    if m["pauses"] and m["pauses"][-1][1] >= m["dur"] - 0.1:
        end = m["pauses"][-1][0]
    return round(m["speech_start"], 2), round(end, 2)

GAP_SAME, GAP_SWAP, GAP_SCENE = 0.30, 0.45, 0.90
OPENING = 7.16   # locked opening-test-v3 (includes the boy's take and the title)

# Each scene: list of events. ("say", take, shots, src_in, src_out) or ("hold", seconds, what)
SC = [
 ("1 Cold open (locked)", [("fixed", OPENING, "opening-test-v3: C1 untying, O2, O3, O4, old man, title")]),
 ("2 Village", [("say","NA","black after title, then V1, V2",0,None)]),
 ("3 Vow", [("say","NB","V3",0,None),("say","R01","V3 push",0,None),("hold",1.0,"dusk settles")]),
 ("4 Rain to harvest", [("say","NC","H1, H2, H3",0,5.74)]),
 ("5 Home", [("say","NC","K1, K2",5.74,15.82),("hold",0.6,"pot and bundles")]),
 ("6 Departure", [("say","NC","D1",15.82,None),("hold",1.2,"cart leaves")]),
 ("7 The tree", [
    ("say","ND","T4, T5",0,None),("say","O01","T6",0,None),
    ("say","NE","T7 / C2 from T8 / C3 from T9 / T9b / T10 / O1",0,None),
    ("hold",0.4,"O3 reused"),("say","S00-opening-reuse","O3 then O2 (same take as the opening)",0,None),
    ("hold",0.6,"O4 reused"),("say","R02","T10d",0,None),
    ("hold",5.0,"C1 full: cover off, rice served; last frame = T10c"),
    ("say","NF","T11",0,None),("say","O02","T11",0,None),("say","R03","T11",0,None),
    ("hold",0.8,"T12 smile begins"),("say","O03","T12 voice-over",0,None),("hold",1.5,"T12 holds; bulls natural")]),
 ("8 Vemulawada", [("say","NG","E1, E2, E3",0,None),("say","R04","E3",0,None),("hold",1.5,"sanctum light")]),
 ("9 The dream", [("say","NH","N1",0,None),("hold",1.0,"lamp flares, no figure"),
    ("say","O04-dream-reuse","N2 (approved take, echo added in the mix)",0,None),("hold",1.2,"echo tail")]),
 ("10 Waking", [("say","NI","C4 from W1",0,None),("hold",1.0,"C4 continues"),("say","R05","W2",0,None),
    ("say","NJ","W3",0,None),("say","R06","W3",0,None),("say","NK","W4",0,1.86),("hold",0.5,"W4")]),
 ("11 The way home", [("say","NK","R1",1.86,None),("say","S01","R1",0,None),("say","NL","R2",0,None),
    ("say","R07","R2",0,None),("hold",5.0,"C5 cart into the sunset"),("hold",3.0,"end title")]),
]
WHO = {k[0]: k for k in ["N","R","S","O"]}
def speaker(t): return t[0]

timeline=[]; t=0.0; scenes=[]; prev=None
for name, evs in SC:
    s0=t
    for e in evs:
        if e[0]=="fixed":
            timeline.append(dict(scene=name,kind="fixed",at=round(t,2),len=e[1],what=e[2])); t+=e[1]; prev=None; continue
        if e[0]=="hold":
            timeline.append(dict(scene=name,kind="hold",at=round(t,2),len=e[1],what=e[2])); t+=e[1]; continue
        _,take,shots,a,b=e
        st,en=trimmed(take)
        a=max(a,st); b=en if b is None else b
        if prev is not None: t+= GAP_SAME if speaker(take)==speaker(prev) else GAP_SWAP
        timeline.append(dict(scene=name,kind="say",take=take,src_in=round(a,2),src_out=round(b,2),at=round(t,2),len=round(b-a,2),shots=shots))
        t+=b-a; prev=take
    scenes.append(dict(scene=name,start=round(s0,2),end=round(t,2),len=round(t-s0,2)))
    t+=GAP_SCENE; prev=None
total=round(t-GAP_SCENE,2)
json.dump(dict(total=total,scenes=scenes,events=timeline),open(EP/"timing-v1.json","w"),ensure_ascii=False,indent=1)

# voice-only reference track
inputs=[]; filt=[]; n=0
for ev in timeline:
    if ev["kind"]!="say": continue
    f=REC/f"{ev['take']}.mp3"; inputs+=["-i",str(f)]
    fx="" if ev["take"]!="O04-dream-reuse" else ",apad=pad_dur=1.2,aecho=0.8:0.6:180|360:0.28|0.14"
    filt.append(f"[{n}:a]atrim={ev['src_in']}:{ev['src_out']},asetpts=PTS-STARTPTS{fx},adelay={int(ev['at']*1000)}|{int(ev['at']*1000)}[a{n}]"); n+=1
filt.append("".join(f"[a{i}]" for i in range(n))+f"amix=inputs={n}:normalize=0,atrim=0:{total+0.5}[out]")
subprocess.run(["ffmpeg","-y","-v","error",*inputs,"-filter_complex",";".join(filt),"-map","[out]","-ar","48000","-ac","1","-b:a","160k",str(EP/"voice-track-v1.mp3")],check=True)

def mmss(x): return f"{int(x//60)}:{x%60:05.2f}"
md=["# Scene timing v1 (from the measured recording, 2 Dec 2026)","",
    f"Total running time: **{mmss(total)}** ({total} s), including the locked 7.2 s opening and a 3 s end title. Music not included.",
    f"Gaps: {GAP_SAME} s same speaker, {GAP_SWAP} s speaker change, {GAP_SCENE} s between scenes. Speech is trimmed of each take's tail silence; nothing is sped up or slowed.","",
    "| Scene | Starts | Length |","|---|---|---|"]
md+= [f"| {s['scene']} | {mmss(s['start'])} | {s['len']:.1f} s |" for s in scenes]
md+=["","## Events","","| At | Len | Scene | Take or hold | Pictures |","|---|---|---|---|---|"]
for ev in timeline:
    if ev["kind"]=="say": md.append(f"| {mmss(ev['at'])} | {ev['len']:.2f} | {ev['scene'].split()[0]} | {ev['take']} ({ev['src_in']} to {ev['src_out']}) | {ev['shots']} |")
    else: md.append(f"| {mmss(ev['at'])} | {ev['len']:.2f} | {ev['scene'].split()[0]} | {ev['kind']} | {ev['what']} |")
open(EP/"timing-v1.md","w").write("\n".join(md)+"\n")
print("total",total); [print(s) for s in scenes]
