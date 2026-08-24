"""Core services used by the command-line interface.

Functions are intentionally small and side effects are separated from planning.
That design makes destructive operations reviewable and the logic easy to test.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
import urllib.request
from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from statistics import fmean
from typing import Iterable


@dataclass(frozen=True)
class Move:
    """One proposed source-to-destination file operation."""

    source: Path
    destination: Path


def build_prompt(goal: str, facts: str, shape: str, guardrail: str, proof: str) -> str:
    """Build and validate the guide's five-part prompt formula."""
    parts = [goal, facts, shape, guardrail, proof]
    if any(not value.strip() for value in parts):
        raise ValueError("All five prompt parts must contain text")
    return " ".join(value.strip().rstrip(".") + "." for value in parts)


def analyse_csv(path: Path, amount_column: str) -> dict:
    """Return count, total, mean and the three highest rows for a numeric column."""
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or amount_column not in reader.fieldnames:
            raise ValueError(f"Column '{amount_column}' was not found")
        rows = list(reader)
    if not rows:
        raise ValueError("CSV contains no data rows")
    parsed: list[tuple[float, dict[str, str]]] = []
    for number, row in enumerate(rows, start=2):
        try:
            amount = float(row[amount_column].replace(",", "").strip())
        except (AttributeError, ValueError) as exc:
            raise ValueError(f"Invalid amount on CSV row {number}") from exc
        parsed.append((amount, row))
    values = [amount for amount, _ in parsed]
    return {
        "row_count": len(parsed),
        "total": sum(values),
        "average": fmean(values),
        "top_three": [row for _, row in sorted(parsed, key=lambda item: item[0], reverse=True)[:3]],
    }


def format_csv_summary(result: dict) -> str:
    """Turn an analysis dictionary into a readable plain-text report."""
    lines = [
        "Sales summary",
        "=============",
        f"Rows: {result['row_count']}",
        f"Total: {result['total']:.2f}",
        f"Average: {result['average']:.2f}",
        "Top three rows:",
    ]
    lines.extend(f"- {json.dumps(row, ensure_ascii=False)}" for row in result["top_three"])
    return "\n".join(lines) + "\n"


FILE_GROUPS = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"},
    "PDFs": {".pdf"},
    "Spreadsheets": {".csv", ".tsv", ".xls", ".xlsx", ".ods"},
    "Installers": {".exe", ".msi", ".dmg", ".pkg", ".deb"},
}


def _group_for(path: Path) -> str:
    for group, suffixes in FILE_GROUPS.items():
        if path.suffix.lower() in suffixes:
            return group
    return "Other"


def plan_folder_organisation(folder: Path) -> list[Move]:
    """Create a non-mutating organisation plan for files directly in *folder*."""
    if not folder.is_dir():
        raise ValueError(f"Not a directory: {folder}")
    return [Move(item, folder / _group_for(item) / item.name) for item in sorted(folder.iterdir()) if item.is_file()]


def execute_moves(plan: Iterable[Move]) -> int:
    """Execute a reviewed plan without overwriting existing files."""
    moves = list(plan)
    collisions = [move.destination for move in moves if move.destination.exists()]
    if collisions:
        raise FileExistsError(f"Destination already exists: {collisions[0]}")
    for move in moves:
        move.destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(move.source), str(move.destination))
    return len(moves)


PHOTO_SUFFIXES = {".jpg", ".jpeg", ".png", ".gif", ".webp"}


def plan_photo_copies(folder: Path, destination: Path, prefix: str) -> list[Move]:
    """Plan date-ordered photo copies; originals remain untouched."""
    photos = sorted(
        (path for path in folder.iterdir() if path.is_file() and path.suffix.lower() in PHOTO_SUFFIXES),
        key=lambda path: (path.stat().st_mtime, path.name.lower()),
    )
    return [
        Move(photo, destination / f"{prefix}-{index:03d}{photo.suffix.lower()}")
        for index, photo in enumerate(photos, start=1)
    ]


def execute_copies(plan: Iterable[Move]) -> int:
    """Copy planned files while preserving metadata and refusing overwrites."""
    moves = list(plan)
    collisions = [move.destination for move in moves if move.destination.exists()]
    if collisions:
        raise FileExistsError(f"Destination already exists: {collisions[0]}")
    for move in moves:
        move.destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(move.source, move.destination)
    return len(moves)


def notes_to_minutes(text: str) -> str:
    """Classify simple tagged notes as decisions, actions or follow-ups."""
    sections: dict[str, list[str]] = defaultdict(list)
    patterns = {
        "Decisions": re.compile(r"^\s*(decision|decided)\s*:\s*(.+)$", re.I),
        "Action Items": re.compile(r"^\s*(action|todo)\s*:\s*(.+)$", re.I),
        "Follow-ups": re.compile(r"^\s*(follow[- ]?up)\s*:\s*(.+)$", re.I),
    }
    for raw_line in text.splitlines():
        line = raw_line.strip(" -\t")
        if not line:
            continue
        for heading, pattern in patterns.items():
            match = pattern.match(line)
            if match:
                sections[heading].append(match.group(2).strip())
                break
        else:
            sections["Notes"].append(line)
    output = ["# Meeting Minutes", ""]
    for heading in ("Decisions", "Action Items", "Follow-ups", "Notes"):
        output.extend([f"## {heading}", ""])
        output.extend(f"- {item}" for item in sections.get(heading, []))
        if not sections.get(heading):
            output.append("- None recorded")
        output.append("")
    return "\n".join(output)


def extract_pdf_text(path: Path) -> tuple[str, int]:
    """Extract local PDF text and return it with the page count."""
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError("Install the project dependencies to process PDFs") from exc
    reader = PdfReader(path)
    pages = [(page.extract_text() or "").strip() for page in reader.pages]
    return "\n\n".join(page for page in pages if page), len(reader.pages)


def summarise_text(text: str, sentence_limit: int = 8) -> list[str]:
    """Create a deterministic extractive summary using word-frequency scoring."""
    if sentence_limit < 1:
        raise ValueError("sentence_limit must be positive")
    # Remove recurring publication furniture before scoring. Without this step,
    # a header repeated on every PDF page can look more important than content.
    cleaned_lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
        and "©" not in line
        and not re.fullmatch(r"\d+", line.strip())
        and "Femi's Agentic AI  ·  Put AI to Work" not in line
    ]
    cleaned = " ".join(cleaned_lines)
    candidates = [part.strip(" \t-") for part in re.split(r"(?<=[.!?])\s+", cleaned) if part.strip()]
    sentences = [
        sentence
        for sentence in candidates
        if 6 <= len(re.findall(r"\b\w+\b", sentence)) <= 60
    ]
    if not sentences:
        return []
    words = re.findall(r"[A-Za-z][A-Za-z'-]{2,}", cleaned.lower())
    stop = {"the", "and", "that", "this", "with", "from", "for", "you", "your", "are", "was", "but", "not", "have", "has", "into"}
    frequencies: dict[str, int] = defaultdict(int)
    for word in words:
        if word not in stop:
            frequencies[word] += 1
    scored = []
    for index, sentence in enumerate(sentences):
        sentence_words = re.findall(r"[A-Za-z][A-Za-z'-]{2,}", sentence.lower())
        score = sum(frequencies[word] for word in sentence_words) / max(len(sentence_words), 1)
        scored.append((score, index, sentence))
    selected = sorted(sorted(scored, reverse=True)[:sentence_limit], key=lambda item: item[1])
    return [sentence for _, _, sentence in selected]


def read_target(target: str, timeout: float = 10.0) -> bytes:
    """Read a local path or HTTP(S) target with a bounded request timeout."""
    if target.startswith(("https://", "http://")):
        request = urllib.request.Request(target, headers={"User-Agent": "AgenticAIWorkbench/1.0"})
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.read()
    return Path(target).read_bytes()


def check_for_change(target: str, state_path: Path) -> dict:
    """Compare a target fingerprint with saved state and update the snapshot."""
    digest = hashlib.sha256(read_target(target)).hexdigest()
    previous = None
    if state_path.exists():
        previous = json.loads(state_path.read_text(encoding="utf-8")).get("sha256")
    result = {
        "target": target,
        "changed": previous is not None and previous != digest,
        "first_check": previous is None,
        "sha256": digest,
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result
