"""Real-ESRGAN x4 upscale (CPU, tiled) for low-res photos.

usage: python upscale.py <model.pth> <out_dir> <img> [<img> ...]
Writes <out_dir>/<same name>, resized so the long side is at most 3840 px. Skips files already done.
"""
import os, sys, time

import numpy as np
import torch
from PIL import Image
from spandrel import ModelLoader

torch.set_num_threads(os.cpu_count() or 4)


def upscale(model, im, tile=256, pad=12):
    x = torch.from_numpy(np.asarray(im, dtype=np.float32) / 255).permute(2, 0, 1)[None]
    _, _, h, w = x.shape
    s = model.scale
    out = torch.zeros(1, 3, h * s, w * s)
    with torch.inference_mode():
        for y0 in range(0, h, tile):
            for x0 in range(0, w, tile):
                y1, x1 = min(y0 + tile, h), min(x0 + tile, w)
                py0, px0 = max(y0 - pad, 0), max(x0 - pad, 0)
                py1, px1 = min(y1 + pad, h), min(x1 + pad, w)
                o = model(x[:, :, py0:py1, px0:px1])
                out[:, :, y0 * s:y1 * s, x0 * s:x1 * s] = o[:, :, (y0 - py0) * s:(y0 - py0 + y1 - y0) * s,
                                                            (x0 - px0) * s:(x0 - px0 + x1 - x0) * s]
    a = (out[0].clamp(0, 1).permute(1, 2, 0).numpy() * 255).round().astype(np.uint8)
    return Image.fromarray(a)


def main():
    model = ModelLoader().load_from_file(sys.argv[1]).eval()
    out_dir = sys.argv[2]; os.makedirs(out_dir, exist_ok=True)
    for p in sys.argv[3:]:
        dst = os.path.join(out_dir, os.path.basename(p))
        if os.path.exists(dst):
            continue
        t = time.time()
        im = Image.open(p).convert("RGB")
        up = upscale(model.model, im)
        k = min(1.0, 3840 / max(up.size))
        if k < 1:
            up = up.resize((round(up.width * k), round(up.height * k)), Image.LANCZOS)
        up.save(dst, quality=93)
        print(os.path.basename(p), im.size, "->", up.size, f"{time.time()-t:.0f}s", flush=True)


if __name__ == "__main__":
    main()
