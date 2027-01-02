"""Invent an original character voice. Usage: python3 design.py otter.wav "description of the voice" "about 25 words this character would say" [pitch]
pitch < 1 makes the voice deeper (0.8 = big and deep), > 1 higher. Writes otter.wav + otter.txt for narrate.py. Never imitate a real person or an existing cartoon character."""
import sys, subprocess, torch, soundfile as sf
from huggingface_hub import snapshot_download
from qwen_tts import Qwen3TTSModel
out, desc, text = sys.argv[1:4]; pitch = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
m = Qwen3TTSModel.from_pretrained(snapshot_download("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign"), device_map="cpu", dtype=torch.bfloat16)
torch.manual_seed(7); w, sr = m.generate_voice_design(text=text, language="English", instruct=desc); sf.write("_d.wav", w[0], sr)
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","_d.wav","-af",f"asetrate={int(sr*pitch)},aresample={sr},atempo={min(2,1.1/pitch):.3f}",out], check=True)
open(out[:-4]+".txt","w").write(text); print("made", out, round(sf.info(out).duration,1), "s")
