# whisper-wrapper

A simple command-line wrapper for [OpenAI Whisper](https://github.com/openai/whisper).

Whispwrap transcribes audio files into plain text using Whisper. It supports both individual files and directories and automatically uses CUDA when available.

## Features

- Transcribe `.wav`, `.mp3`, `.m4a`, and `.flac` files
- Batch-transcribe all supported audio files in a directory
- Choose a Whisper model with `--model`
- Specify the spoken language with `--language`
- Automatically use CUDA when available, otherwise fall back to CPU
- Confirm before overwriting existing files
- Output plain UTF-8 `.txt` files

## Requirements

- Linux (tested on WSL Ubuntu and CachyOS)
- Python 3.12 or later
- [uv](https://docs.astral.sh/uv/)
- `ffmpeg`

Whisper requires `ffmpeg` to read audio files.

On Ubuntu / WSL:

```bash
sudo apt update
sudo apt install ffmpeg
```

## Installation

The recommended way to install Whispwrap is with `uv tool`.

```bash
uv tool install git+https://github.com/yonep3904/whisper-wrapper.git
```

If the installed command is not available in your shell, run:

```bash
uv tool update-shell
```

and restart your shell.

To upgrade Whispwrap later:

```bash
uv tool upgrade whisper-wrapper
```

To uninstall it:

```bash
uv tool uninstall whisper-wrapper
```

### Alternative installation

If you do not want uv to manage Whispwrap as a tool, clone the repository and use the provided installer:

```bash
git clone https://github.com/yonep3904/whisper-wrapper.git
cd whisper-wrapper
./scripts/install.sh
```

This installs Whispwrap under the user's local directories without modifying the system Python environment.

To remove this installation:

```bash
./scripts/uninstall.sh
```

## Usage

Transcribe an audio file:

```bash
whispwrap lecture.mp3
```

This creates:

```text
lecture.txt
```

Specify the output file:

```bash
whispwrap lecture.mp3 transcript.txt
```

Specify the language:

```bash
whispwrap lecture.mp3 --language ja
```

or:

```bash
whispwrap listening.mp3 -l en
```

If the language is omitted, Whisper detects it automatically.

Choose a model:

```bash
whispwrap lecture.mp3 --model large-v3
```

or:

```bash
whispwrap lecture.mp3 -m turbo
```

Transcribe all supported audio files in a directory:

```bash
whispwrap lectures/
```

The resulting `.txt` files are written into the same directory.

Specify a separate output directory:

```bash
whispwrap lectures/ transcripts/
```

Existing output files require confirmation before they are overwritten. To overwrite them without confirmation:

```bash
whispwrap lectures/ transcripts/ --overwrite
```

Show all available options:

```bash
whispwrap -h
```

## Input and output behavior

| Input     | Output    | Behavior                                     |
| --------- | --------- | -------------------------------------------- |
| File      | Omitted   | Write `<stem>.txt` next to the input file    |
| File      | File      | Write to the specified output file           |
| Directory | Omitted   | Write `.txt` files into the input directory  |
| Directory | Directory | Write `.txt` files into the output directory |

Supported input formats are:

```text
.wav  .mp3  .m4a  .flac
```

## Models

Whispwrap supports the following multilingual Whisper models:

```text
tiny
base
small
medium
large-v1
large-v2
large-v3
turbo
```

The default model is:

```text
large-v3
```

`large-v3` provides high transcription accuracy but requires considerably more compute and memory than the smaller models.

The first use of a model may take additional time because Whisper needs to download its model weights.

## GPU acceleration

Whispwrap automatically uses CUDA when PyTorch reports that CUDA is available.

Otherwise, transcription runs on the CPU.

You can see the selected device when transcription starts:

```text
Model: large-v3  Device: GPU (CUDA)
```

or:

```text
Model: large-v3  Device: CPU
```

GPU availability depends on your PyTorch, NVIDIA driver, CUDA, and WSL/Linux configuration.

## Development

Clone the repository and synchronize the development environment:

```bash
git clone https://github.com/<USERNAME>/whisper-wrapper.git
cd whisper-wrapper
uv sync
```

Run the CLI without installing it globally:

```bash
uv run whispwrap -h
```

Run Ruff:

```bash
uv run ruff check .
```

Format the source code:

```bash
uv run ruff format .
```

## License

Whispwrap is released under the MIT License.

This project uses [OpenAI Whisper](https://github.com/openai/whisper), PyTorch, Typer, and their respective dependencies. These third-party projects are distributed under their own licenses.
