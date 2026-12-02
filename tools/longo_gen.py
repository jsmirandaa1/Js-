# Vídeo longo (formato documentário): gera narração por segmento (Piper) e imagens (SD-Turbo local, CPU).
# Uso: WORK=work/cesio python3 tools/longo_gen.py roteiros/longo-cesio137.json [voz|img|tudo]
# SD-Turbo = Stability AI Community License (uso comercial grátis abaixo de US$1M/ano; registrar em stability.ai/community-license)
import os, sys, json, subprocess
J = json.load(open(sys.argv[1])); WK = os.environ.get("WORK", "work/longo"); what = sys.argv[2] if len(sys.argv) > 2 else "tudo"
os.makedirs(f"{WK}/voz", exist_ok=True); os.makedirs(f"{WK}/img", exist_ok=True)
VOICE = os.environ.get("VOICE", "work/voices/pt_BR-faber-medium.onnx")

if what in ("voz", "tudo"):
    for i, s in enumerate(J["segmentos"]):
        out = f"{WK}/voz/{i:03d}.wav"
        if os.path.exists(out): continue
        subprocess.run(["python3", "-m", "piper", "-m", VOICE, "--length-scale", "1.0", "--sentence-silence", "0.35", "-f", out],
                       input=s["t"], text=True, check=True, capture_output=True)
    print("voz ok")

if what in ("img", "tudo"):
    import torch
    from diffusers import AutoPipelineForText2Image
    torch.set_num_threads(os.cpu_count())
    p = AutoPipelineForText2Image.from_pretrained("stabilityai/sd-turbo", torch_dtype=torch.float32)
    p.set_progress_bar_config(disable=True)
    jobs = [(f"{WK}/img/capa.png", J["capa_prompt"], 7)]
    for i, s in enumerate(J["segmentos"]):
        for k, pr in enumerate(s["p"]): jobs.append((f"{WK}/img/{i:03d}_{k}.png", pr + J["estilo"], 100 + i * 10 + k))
    for n, (out, pr, seed) in enumerate(jobs):
        if os.path.exists(out): continue
        im = p(pr, num_inference_steps=2, guidance_scale=0.0, width=768, height=432, generator=torch.manual_seed(seed)).images[0]
        im.save(out); print(f"{n+1}/{len(jobs)} {out}", flush=True)
    print("img ok")
