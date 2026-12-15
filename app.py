import os
from pathlib import Path
import tempfile

os.environ["TORCH_HOME"] = str(Path(__file__).parent / "model_cache")

import gradio as gr
import numpy as np
import soundfile as sf
import torch
from scipy.signal import resample_poly
from math import gcd
from encodec import EncodecModel

torch.set_num_threads(4)

RATES = [(1.5, 2), (3.0, 4), (6.0, 8), (12.0, 16), (24.0, 32)]
_model = None


def compare(path):
    global _model
    if not path:
        raise gr.Error("Please upload an audio file first.")
    try:
        audio, rate = sf.read(path, dtype="float32", always_2d=True)
    except Exception as exc:
        raise gr.Error(f"Could not read the audio file: {exc}") from exc
    if audio.shape[0] == 0:
        raise gr.Error("The audio file is empty.")
    # Use the same mono, 24 kHz reference for all comparisons.
    audio = audio.mean(axis=1)
    if rate != 24000:
        divisor = gcd(rate, 24000)
        audio = resample_poly(audio, 24000 // divisor, rate // divisor).astype("float32")
    if _model is None:
        _model = EncodecModel.encodec_model_24khz().eval()
    wave = torch.from_numpy(np.ascontiguousarray(audio)).view(1, 1, -1)
    output_dir = Path(tempfile.mkdtemp(prefix="encodec_demo_"))
    reference_path = output_dir / "reference.wav"
    sf.write(reference_path, audio, 24000, subtype="FLOAT")
    outputs = [str(reference_path)]
    with torch.inference_mode():
        for bandwidth, expected in RATES:
            _model.set_target_bandwidth(bandwidth)
            frames = _model.encode(wave)
            if frames[0][0].shape[1] != expected:
                raise gr.Error("The number of codebooks does not match the configuration.")
            decoded = _model.decode(frames)[0, 0, :len(audio)].cpu().numpy()
            output_path = output_dir / f"encodec_{expected}.wav"
            sf.write(output_path, decoded, 24000, subtype="FLOAT")
            outputs.append(str(output_path))
    return outputs


with gr.Blocks(title="EnCodec Comparison") as demo:
    gr.Markdown(
        "# RVQ Audio Comparison\n"
        "Upload a speech recording and generate all versions to compare them side by side. "
        "EnCodec 24 kHz mono model. Bitrates are nominal, without entropy coding."
    )
    source = gr.Audio(label="Input audio", type="filepath", sources=["upload"])
    button = gr.Button("Generate comparisons", variant="primary")
    gr.Markdown("The reference is converted to mono and 24 kHz for a fair comparison.")
    reference = gr.Audio(label="Processed reference · mono, 24 kHz", type="numpy")
    results = [
        gr.Audio(label=f"{count} codebooks · {rate:g} kbps", type="numpy")
        for rate, count in RATES
    ]
    button.click(compare, inputs=source, outputs=[reference, *results])

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", inbrowser=False)


