# EnCodec demo on Windows

In PowerShell, from this folder, run:

    .\.venv\Scripts\python.exe app.py

Open the local address shown in the terminal. Upload a WAV or FLAC audio file
and select "Generate comparisons". All six players remain visible together.

The .venv environment uses the Python packages installed on this computer and
a locally installed copy of EnCodec. Model weights are stored in model_cache.
The initial download of the weights requires an internet connection. Processing
runs on the CPU and may take some time. The kbps values are nominal index
bitrates, not the size of the WAV files.
