from pathlib import Path
from argparse import ArgumentParser
import whisper
from typing import Literal
from collections import Counter

MODELS = ["tiny", "base", "small", "medium", "large"]
Model = Literal["tiny", "base", "small", "medium", "large"]


def main():
    io_pairs, model_name = argument_parser()

    for input_file, output_file in io_pairs:
        transcription = stt(input_file, model_name)
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(transcription)


def argument_parser() -> tuple[list[tuple[Path, Path]], Model]:
    arg_parser = ArgumentParser(
        description="Speech-to-Text Transcription using Whisper Model"
    )
    arg_parser.add_argument(
        "input",
        type=str,
        help="Path to the input audio file or directory containing audio files",
    )
    arg_parser.add_argument(
        "output",
        type=str,
        help="Path to save directory to save transcriptions",
    )
    arg_parser.add_argument(
        "--model",
        type=str,
        default="base",
        help="Size of the Whisper model to use (default: base, options: tiny, base, small, medium, large)",
    )
    args = arg_parser.parse_args()

    # input
    input_path = Path(args.input)
    if not input_path.exists():
        raise ValueError("Input path does not exist.")
    if input_path.is_file() and input_path.suffix not in [".wav", ".mp3", ".m4a"]:
        raise ValueError(
            "Input file must be an audio file with .wav, .mp3, or .m4a extension."
        )
    if input_path.is_dir() and not any(
        file.suffix in [".wav", ".mp3", ".m4a"] for file in input_path.glob("*")
    ):
        raise ValueError(
            "Input directory must contain at least one audio file with .wav, .mp3, or .m4a extension."
        )

    input_files: list[Path]

    if input_path.is_file():
        input_files = [input_path]
    else:
        input_files = [
            file
            for file in input_path.glob("*")
            if file.suffix in [".wav", ".mp3", ".m4a"]
        ]

    # output
    output_path = Path(args.output)
    output_dir = (
        output_path if output_path and output_path.is_dir() else input_path.parent
    )

    counter = Counter(file.stem for file in input_files)
    output_files = [
        output_dir / f"{file.stem}{file.suffix if counter[file.stem] > 1 else ''}.txt"
        for file in input_files
    ]

    # model validation
    model: Model = args.model
    if model not in MODELS:
        raise ValueError(f"Invalid model name. Choose from {', '.join(MODELS)}.")

    return list(zip(input_files, output_files)), model


def stt(input_file: Path, model_name: Model) -> str:
    """
    Perform speech-to-text transcription on the given audio file using the Whisper model.

    Args:
        input_file (Path): Path to the input audio file.
        model_name (Literal["tiny", "base", "small", "medium", "large"]): Name of the Whisper model to use.

    Returns:
        str: Transcribed text from the audio file.
    """
    model = whisper.load_model(model_name)
    result = model.transcribe(str(input_file))

    text = result["text"]
    return text if isinstance(text, str) else " ".join(text)


if __name__ == "__main__":
    main()
