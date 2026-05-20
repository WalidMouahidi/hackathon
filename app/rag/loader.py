from __future__ import annotations

from pathlib import Path

from app.config import get_settings


def load_markdown_documents(directory: str | None = None) -> list[dict]:
    settings = get_settings()
    raw_dir = Path(directory or settings.raw_data_dir)
    documents: list[dict] = []

    for path in sorted(raw_dir.glob("*.md")):
        documents.append(
            {
                "source": str(path),
                "filename": path.name,
                "text": path.read_text(encoding="utf-8"),
            }
        )
    return documents

