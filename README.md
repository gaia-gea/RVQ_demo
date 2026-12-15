# RVQ audio comparison demo

## Linux setup



```bash
bash install_linux.sh
.venv-linux/bin/python app.py
```

The installer uses `python3` by default. 

Open the local address shown in the terminal, upload a WAV or FLAC audio file,
and select **Generate comparisons**. All six players remain visible together.

The model weights are downloaded on first use and cached in `model_cache`.
Internet access is needed for installation and the first model download.

## Existing Windows setup

```powershell
.\.venv\Scripts\python.exe app.py
```

The existing Windows environment uses packages installed on this computer.

The demo converts audio to mono at 24 kHz. Processing runs on the CPU and may
take some time. The kbps values are nominal index bitrates, not WAV file sizes.
