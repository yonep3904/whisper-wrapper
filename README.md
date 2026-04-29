# Whisper Wrapper

OPENAI の Whisper をラップして、音声ファイルの文字起こしを CLI で簡単に行えるスクリプト。

## Installation

パッケージマネージャーとして [uv](https://docs.astral.sh/uv/) を使用しています。

```bash
# Clone the repository
git clone https://github.com/yonep3904/whisper-wrapper.git

# Navigate to the project directory
cd whisper-wrapper

# Install the required dependencies
uv sync

```

## Usage

```bash
# uv run main.py [input file or directory] [output directory] --model [model name]

# Transcribe a single audio file
uv run main.py ./audio.mp3 .

# Transcribe all audio files in a directory
uv run main.py ./audio_directory ./audio_transcriptions --model base

# Transcribe a single audio file using the large model
uv run main.py ./audio.wav . --model large
```
