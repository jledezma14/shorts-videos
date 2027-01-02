"""Channel narrator. Usage: python3 narrate.py dad|how|snout|wombat|path/to/new_voice.wav lines.json outdir
(a new_voice.wav made by design.py has its text beside it in new_voice.txt)
lines.json = list of spoken lines. Writes outdir/00.wav, 01.wav ... (24 kHz mono, trimmed) and outdir/report.json.
Original synthetic voices (not copies of a real person). Model: Qwen3-TTS 0.6B Base, Apache-2.0."""
import sys, os, json, re, difflib, numpy as np, soundfile as sf, torch
from scipy.signal import resample_poly
HERE = os.path.dirname(os.path.abspath(__file__))
REF = {"dad": "Nobody ever showed you how to use a fire extinguisher? I've got you! Just remember four letters: P, A, S, S. Pull the pin. Aim at the base, not the flames! Squeeze the handle, and sweep side to side. See? You've totally got this. What should Dad have taught you next?",
       "how": "Your fridge doesn't make cold. It steals heat! Wait, what? Yep! A liquid runs through tiny pipes, soaking up warmth from your food. Then a pump squeezes it, and dumps that heat out the back. That's why it's warm behind there! Pretty sneaky, right? What should I explain next?"}
REF["snout"] = "I built a castle! Guess what it's made of! It started with a doodle. One big potato! Two round ears! One big nose! And four stubby legs! Wombat... wake up! Ooh! Free building blocks! Your poop is SQUARE?! But... why? True fact! Wombats are the only animals known to poop cubes! Sooo... who wants a castle?"
REF["wombat"] = "Good day, mate! Be right back. Mate. That's my poop. Yep! Up to a hundred cubes a day! Scientists think it's so they don't roll away! I leave them on rocks and logs, to say: I live here!"
def squeeze(x, sr, mx=.22):
    e = np.sqrt(np.convolve(x**2, np.ones(480)/480, "same")); q = e < .01; out = []; i = 0
    while i < len(x):
        j = i
        while j < len(x) and q[j] == q[i]: j += 1
        s = x[i:j]; M = int(mx*sr)
        if q[i] and len(s) > M:
            a, b = s[:M//2].copy(), s[-(M//2):].copy(); f = np.linspace(0, 1, 120); a[-120:] *= f[::-1]; b[:120] *= f; s = np.r_[a, b]
        out.append(s); i = j
    return np.concatenate(out)
def tidy(x, sr):
    g = np.where(abs(x) > .012)[0]
    if len(g) < 100: return x
    x = squeeze(x[max(0, g[0]-700):g[-1]+1900].astype("f8"), sr); h = 200; x[:h] *= np.linspace(0, 1, h); x[-h:] *= np.linspace(1, 0, h)
    return x*.85/abs(x).max()
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")).split()
if __name__ == "__main__":
    voice, lines, out = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]; os.makedirs(out, exist_ok=True)
    from huggingface_hub import snapshot_download
    from qwen_tts import Qwen3TTSModel
    from faster_whisper import WhisperModel
    m = Qwen3TTSModel.from_pretrained(snapshot_download("Qwen/Qwen3-TTS-12Hz-0.6B-Base"), device_map="cpu", dtype=torch.bfloat16)
    w = WhisperModel("small.en", device="cpu", compute_type="int8")
    own = voice.endswith(".wav")
    p = m.create_voice_clone_prompt(ref_audio=voice if own else f"{HERE}/{voice}.wav", ref_text=open(voice[:-4]+".txt").read().strip() if own else REF[voice])
    best = {}; todo = list(range(len(lines)))
    for attempt in range(3):
        torch.manual_seed(100+attempt)
        for c in range(0, len(todo), 4):
            ids = todo[c:c+4]; wav, sr = m.generate_voice_clone(text=[lines[i] for i in ids], language=["English"]*len(ids), voice_clone_prompt=p)
            for i, x in zip(ids, wav):
                x = tidy(np.asarray(x), sr); heard = " ".join(s.text for s in w.transcribe(resample_poly(x, 2, 3).astype("f4"))[0])
                wps = len(norm(lines[i]))/(len(x)/sr); r = difflib.SequenceMatcher(None, " ".join(norm(lines[i])), " ".join(norm(heard))).ratio()
                score = r - (.3 if wps < 1.3 or wps > 5.5 else 0)
                if i not in best or score > best[i]["score"]: best[i] = dict(score=score, heard=heard.strip(), wps=round(wps, 2), dur=round(len(x)/sr, 2)); sf.write(f"{out}/{i:02d}.wav", x, sr)
        todo = [i for i in todo if best[i]["score"] < .9]
        if not todo: break
    json.dump([dict(line=lines[i], **best[i]) for i in range(len(lines))], open(f"{out}/report.json", "w"), indent=1)
    for i in range(len(lines)): print(i, round(best[i]["score"], 2), best[i]["dur"], "|", lines[i], "|", best[i]["heard"])
