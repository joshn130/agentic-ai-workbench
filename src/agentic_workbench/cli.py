"""Command-line entry points for the Agentic AI Workbench."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .core import (
    analyse_csv,
    build_prompt,
    check_for_change,
    execute_copies,
    execute_moves,
    extract_pdf_text,
    format_csv_summary,
    notes_to_minutes,
    plan_folder_organisation,
    plan_photo_copies,
    summarise_text,
)


def _write_new(path: Path, text: str) -> None:
    if path.exists():
        raise FileExistsError(f"Refusing to overwrite existing file: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="agentic-workbench", description="Safe everyday automation tools")
    commands = parser.add_subparsers(dest="command", required=True)

    prompt = commands.add_parser("prompt", help="build a five-part agent prompt")
    for name in ("goal", "facts", "shape", "guardrail", "proof"):
        prompt.add_argument(f"--{name}", required=True)

    csv_parser = commands.add_parser("csv", help="analyse a numeric CSV column")
    csv_parser.add_argument("file", type=Path)
    csv_parser.add_argument("--amount-column", default="amount")
    csv_parser.add_argument("--output", type=Path)

    organise = commands.add_parser("organise-plan", help="plan or approve folder organisation")
    organise.add_argument("folder", type=Path)
    organise.add_argument("--approve", action="store_true")

    photos = commands.add_parser("photos", help="copy photos with date-ordered names")
    photos.add_argument("folder", type=Path)
    photos.add_argument("destination", type=Path)
    photos.add_argument("--prefix", default="Holiday")
    photos.add_argument("--approve", action="store_true")

    minutes = commands.add_parser("minutes", help="format tagged notes as meeting minutes")
    minutes.add_argument("file", type=Path)
    minutes.add_argument("--output", type=Path)

    pdf = commands.add_parser("pdf-summary", help="make a local extractive PDF summary")
    pdf.add_argument("file", type=Path)
    pdf.add_argument("--sentences", type=int, default=8)
    pdf.add_argument("--output", type=Path)

    watch = commands.add_parser("watch", help="compare a file or URL with its previous fingerprint")
    watch.add_argument("target")
    watch.add_argument("--state", type=Path, required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = make_parser().parse_args(argv)
    if args.command == "prompt":
        print(build_prompt(args.goal, args.facts, args.shape, args.guardrail, args.proof))
    elif args.command == "csv":
        report = format_csv_summary(analyse_csv(args.file, args.amount_column))
        _write_new(args.output, report) if args.output else print(report, end="")
    elif args.command == "organise-plan":
        plan = plan_folder_organisation(args.folder)
        for move in plan:
            print(f"{move.source.name} -> {move.destination.relative_to(args.folder)}")
        print(f"Moved {execute_moves(plan)} file(s)." if args.approve else "Dry run only. Re-run with --approve to move files.")
    elif args.command == "photos":
        plan = plan_photo_copies(args.folder, args.destination, args.prefix)
        for move in plan:
            print(f"{move.source.name} -> {move.destination.name}")
        print(f"Copied {execute_copies(plan)} photo(s)." if args.approve else "Dry run only. Re-run with --approve to copy files.")
    elif args.command == "minutes":
        report = notes_to_minutes(args.file.read_text(encoding="utf-8"))
        _write_new(args.output, report) if args.output else print(report)
    elif args.command == "pdf-summary":
        text, pages = extract_pdf_text(args.file)
        report = f"PDF pages: {pages}\n\n" + "\n".join(f"- {item}" for item in summarise_text(text, args.sentences)) + "\n"
        _write_new(args.output, report) if args.output else print(report, end="")
    elif args.command == "watch":
        print(json.dumps(check_for_change(args.target, args.state), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

