"""Compose transparent motion frames over one immutable background. No synthetic motion fallback."""
import json, hashlib, os
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
def compose(background, frames, output, duration=120):
    bg=Image.open(background).convert("RGB")
    rendered=[]
    for path in frames:
        with Image.open(path) as src:
            if src.mode!="RGBA" or src.size!=bg.size:
                raise ValueError(f"Expected full-canvas RGBA frame: {path}")
            if src.getchannel("A").getextrema()!=(0,255):
                raise ValueError(f"Missing transparent or opaque pixels: {path}")
            frame=bg.copy()
            frame.paste(src,(0,0),src)
            rendered.append(frame)
    if len(rendered)<2: raise ValueError("At least two frames required")
    if all(f.tobytes()==rendered[0].tobytes() for f in rendered): raise ValueError("No motion")
    output.parent.mkdir(parents=True,exist_ok=True)
    tmp=output.with_suffix(".tmp.webp")
    rendered[0].save(tmp,format="WEBP",save_all=True,append_images=rendered[1:],duration=duration,loop=0,lossless=True)
    with Image.open(tmp) as check:
        if check.n_frames<2: raise ValueError("Export is not animated")
        for i,expected in enumerate(rendered):
            check.seek(i)
            if check.convert("RGB").tobytes()!=expected.tobytes(): raise ValueError("Export frame mismatch")
    os.replace(tmp,output)
    return hashlib.sha256(output.read_bytes()).hexdigest()

def main():
    queue=json.loads((ROOT/"production/functional-animation-queue.json").read_text(encoding="utf-8"))["queue"]
    bg=ROOT/"production/assets/athletico-fixed-v1.png"
    results=[]
    for job in queue:
        key=job["id"].replace(":","-")
        folder=ROOT/"production/frames"/job["character"]/key
        frames=sorted(folder.glob("*.png"))
        try:
            if not bg.is_file() or not frames: raise ValueError("Missing background or motion frames")
            digest=compose(bg,frames,ROOT/job["output"])
            results.append({"id":job["id"],"status":"rendered-needs-visual-qa","sha256":digest})
        except Exception as exc:
            results.append({"id":job["id"],"status":"blocked","reason":str(exc)})
    (ROOT/"production/render-report.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
    print(json.dumps({"total":len(results),"rendered":sum(x["status"].startswith("rendered") for x in results)}))
    return int(any(x["status"]=="blocked" for x in results))
if __name__=="__main__": raise SystemExit(main())
