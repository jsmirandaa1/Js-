# Trilha original "tocante" (piano + cordas) composta em MIDI e renderizada com FluidSynth (FluidR3_GM, licença MIT).
# Uso: python3 tools/trilha_piano.py saida.wav DURACAO_SEGUNDOS [seed]
import sys, random, subprocess, os
import mido
OUT = sys.argv[1]; DUR = float(sys.argv[2]); random.seed(int(sys.argv[3]) if len(sys.argv) > 3 else 7)
BPM = 66; TPB = 480; BAR = 4 * TPB; SEC_BAR = 4 * 60 / BPM
mid = mido.MidiFile(ticks_per_beat=TPB)
def track(ch, prog, vol, rev=90, name=""):
    t = mido.MidiTrack(); mid.tracks.append(t)
    t.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM)))
    t.append(mido.Message("program_change", channel=ch, program=prog))
    t.append(mido.Message("control_change", channel=ch, control=7, value=vol))
    t.append(mido.Message("control_change", channel=ch, control=91, value=rev))
    return t
ev = {k: [] for k in ("pno", "str", "vc", "mel")}
def note(k, ch, start, dur, n, v): ev[k] += [(start, "on", ch, n, v), (start + dur, "off", ch, n, 0)]
def cc(k, ch, start, c, v): ev[k].append((start, "cc", ch, c, v))

# progressões (raiz MIDI, tipo) – menor, melancólico
Am, F, C, G, Dm, Em, E = (57, "m"), (53, "M"), (48, "M"), (55, "M"), (50, "m"), (52, "m"), (52, "M")
PROGS = [[Am, F, C, G], [Am, F, C, E], [Dm, Am, F, G], [F, G, Em, Am], [Am, Dm, F, E]]
def triad(r, q): return [r, r + (3 if q == "m" else 4), r + 7]
MOTIF = [[0, 2, 1], [2, 1, 0], [1, 2, 3], [2, 0, 1]]  # graus da tríade/oitava

nbars = int(DUR / SEC_BAR) + 2
# forma: intro (piano solo) -> tema (piano+cordas+melodia) -> seções alternando intensidade
for b in range(nbars):
    sec = b // 8; prog = PROGS[(sec * 3) % len(PROGS)] if sec else PROGS[0]
    r, q = prog[b % 4]; ch_notes = triad(r, q); t0 = b * BAR
    inten = 0 if sec == 0 else (2 if sec in (1, 4, 9, 14) or sec % 5 == 0 else 1)
    if b >= nbars - 4: inten = 0
    # piano: arpejo em colcheias (mão direita) + baixo
    pat = [0, 1, 2, 1 + 3, 2, 1, 0 + 3, 1]
    up = ch_notes + [n + 12 for n in ch_notes]
    for i in range(8):
        n = up[[0, 1, 2, 4, 3, 2, 4, 1][i]] + 12
        note("pno", 0, t0 + i * TPB // 2, TPB, n, 44 + random.randint(-4, 4) + (8 if i == 0 else 0) + inten * 6)
    note("pno", 0, t0, BAR, r - 12, 58 + inten * 6)
    note("pno", 0, t0 + 2 * TPB, 2 * TPB, r - 5, 44)
    # cordas: acordes sustentados com crescendo
    if inten >= 1:
        for n in ch_notes: note("str", 1, t0, BAR, n, 70 + inten * 10)
        note("vc", 2, t0, BAR, r - 12, 72 + inten * 8)
        for k in range(8): cc("str", 1, t0 + k * BAR // 8, 11, min(127, 60 + inten * 22 + k * 4))
    # melodia (piano agudo) nas seções intensas
    if inten == 2:
        m = MOTIF[b % 4]; mn = [ (ch_notes + [n + 12 for n in ch_notes])[x] + 24 for x in m]
        note("mel", 3, t0, int(TPB * 1.5), mn[0], 62); note("mel", 3, t0 + int(TPB * 1.5), TPB // 2, mn[1], 54)
        note("mel", 3, t0 + 2 * TPB, 2 * TPB, mn[2], 58)

tr = {"pno": track(0, 0, 100, 80), "str": track(1, 48, 92, 110), "vc": track(2, 42, 85, 100), "mel": track(3, 0, 95, 90)}
for k, t in tr.items():
    last = 0
    for (tm, kind, ch, a, b) in sorted(ev[k], key=lambda e: (e[0], e[1] == "on")):
        d = tm - last; last = tm
        if kind == "cc": t.append(mido.Message("control_change", channel=ch, control=a, value=b, time=d))
        else: t.append(mido.Message("note_on" if kind == "on" else "note_off", channel=ch, note=a, velocity=b, time=d))
mp = OUT.replace(".wav", ".mid"); mid.save(mp)
subprocess.run(["fluidsynth", "-ni", "-g", "0.6", "-r", "44100", "-F", OUT + ".raw.wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", mp], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", OUT + ".raw.wav", "-t", str(DUR), "-af",
                f"aecho=0.8:0.6:60|120:0.25|0.18,afade=t=in:d=2,afade=t=out:st={DUR-6}:d=6,loudnorm=I=-18", "-ac", "1", "-ar", "44100", OUT], check=True)
os.remove(OUT + ".raw.wav"); print("ok", OUT)
