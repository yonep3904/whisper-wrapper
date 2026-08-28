"""Transcribe audio files using OpenAI Whisper.

Input       Output        Behavior
-----------------------------------------------
file        omitted       Write <stem>.txt next to the input file
file        file          Write to the specified output file
directory   omitted       Write .txt files into the input directory
directory   directory     Write .txt files into the output directory
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from .transcriber import ModelName, Transcriber

SUPPORTED_EXTENSIONS = frozenset({".wav", ".mp3", ".m4a", ".flac"})
console = Console()


@dataclass(frozen=True)
class TranscriptionJob:
    input_path: Path
    output_path: Path


def resolve_jobs(
    input_path: Path,
    output_path: Path | None,
    supported_extensions: frozenset[str] = SUPPORTED_EXTENSIONS,
) -> list[TranscriptionJob]:
    """Resolve input/output paths into individual transcription jobs."""
    if input_path.is_file():
        if input_path.suffix.lower() not in supported_extensions:
            raise typer.BadParameter(f"Unsupported input format: {input_path.suffix}")

        if output_path is None:
            output_path = input_path.with_suffix(".txt")
        elif output_path.exists() and output_path.is_dir():
            raise typer.BadParameter("Output must be a file when input is a file.")

        return [TranscriptionJob(input_path, output_path)]

    if input_path.is_dir():
        if output_path is None:
            output_dir = input_path
        else:
            if output_path.exists() and not output_path.is_dir():
                raise typer.BadParameter(
                    "Output must be a directory when input is a directory."
                )

            output_dir = output_path

        input_files = sorted(
            path
            for path in input_path.iterdir()
            if path.is_file() and path.suffix.lower() in supported_extensions
        )

        return [
            TranscriptionJob(input_file, output_dir / f"{input_file.stem}.txt")
            for input_file in input_files
        ]

    raise typer.BadParameter(f"Input is neither a file nor a directory: {input_path}")


def should_overwrite(
    output_file: Path,
    overwrite: bool,
) -> bool:
    """Return whether an output file may be written."""
    if not output_file.exists():
        return True

    if overwrite:
        return True

    return typer.confirm(f"{output_file} already exists. Overwrite?")


def main(
    input_path: Annotated[
        Path,
        typer.Argument(
            exists=True,
            readable=True,
            help="Audio file or directory containing audio files.",
        ),
    ],
    output_path: Annotated[
        Path | None,
        typer.Argument(
            help="Output text file or directory.",
        ),
    ] = None,
    model: Annotated[
        ModelName,
        typer.Option(
            "--model",
            "-m",
            help="Whisper model to use.",
        ),
    ] = ModelName.LARGE_V3,
    language: Annotated[
        str | None,
        typer.Option(
            "--language",
            "-l",
            help="Language of the audio, e.g. ja, en. Auto-detect if omitted.",
        ),
    ] = None,
    overwrite: Annotated[
        bool,
        typer.Option(
            "--overwrite",
            help="Overwrite existing output files without confirmation.",
        ),
    ] = False,
) -> None:
    """Transcribe audio files using OpenAI Whisper."""

    jobs = resolve_jobs(input_path, output_path)
    if not jobs:
        console.print("[yellow]No supported audio files found.[/yellow]")
        raise typer.Exit()

    jobs = [job for job in jobs if should_overwrite(job.output_path, overwrite)]
    if not jobs:
        console.print("[yellow]No files to transcribe.[/yellow]")
        raise typer.Exit()

    console.print(f"Transcription jobs: [bold cyan]{len(jobs)}[/bold cyan]")

    with console.status(
        f"Loading model [bold]{model.value}[/bold] ...",
        spinner="dots",
    ):
        transcriber = Transcriber(model_name=model, language=language)

    device = transcriber.device
    device_label = (
        "[bold green]GPU (CUDA)[/bold green]"
        if device == "cuda"
        else "[bold yellow]CPU[/bold yellow]"
    )

    console.print(
        f"Model: [bold cyan]{model.value}[/bold cyan]  Device: {device_label}"
    )

    for job in jobs:
        job.output_path.parent.mkdir(parents=True, exist_ok=True)

        with console.status(
            f"Transcribing [bold cyan]{job.input_path}[/bold cyan] "
            f"→ [cyan]{job.output_path}[/cyan]",
            spinner="dots",
        ):
            text = transcriber.transcribe(job.input_path)
            job.output_path.write_text(text + "\n", encoding="utf-8")

        console.print(
            f"[green]✓[/green] Transcribed "
            f"[bold cyan]{job.input_path}[/bold cyan] "
            f"→ [cyan]{job.output_path}[/cyan]"
        )


def cli() -> None:
    app = typer.Typer(
        context_settings={
            "help_option_names": ["-h", "--help"],
        }
    )

    app.command()(main)
    app()


if __name__ == "__main__":
    cli()
