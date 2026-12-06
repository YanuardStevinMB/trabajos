from __future__ import annotations

import re
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "07_entrega_final_actividad6.md"
OUTPUT = ROOT / "docs" / "Actividad6_Entrega_Final_AgroVision_3_1_FINAL.pdf"


def clean_markdown(text: str) -> list[str]:
    lines: list[str] = []
    for raw in text.splitlines():
        line = raw.rstrip()
        if line.startswith("~~~"):
            continue
        line = re.sub(r"^#{1,6}\\s*", "", line)
        line = line.replace("**", "")
        line = line.replace(chr(96), "")
        if not line:
            lines.append("")
            continue
        wrapped = textwrap.wrap(line, width=92, subsequent_indent="  ") or [""]
        lines.extend(wrapped)
    return lines


def pdf_escape(value: str) -> str:
    value = value.encode("latin-1", "replace").decode("latin-1")
    return value.replace("\\\\", "\\\\\\\\").replace("(", "\\(").replace(")", "\\)")


def build_pdf(lines: list[str]) -> bytes:
    width, height = 612, 792
    margin_x, start_y = 54, 742
    line_height = 13
    max_lines = 49

    pages = [lines[i:i + max_lines] for i in range(0, len(lines), max_lines)] or [[]]
    objects: list[bytes] = []

    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    page_ids = []
    content_ids = []
    next_id = 4
    for _ in pages:
        page_ids.append(next_id)
        content_ids.append(next_id + 1)
        next_id += 2

    kids = " ".join(f"{pid} 0 R" for pid in page_ids)
    objects.append(f"<< /Type /Pages /Kids [ {kids} ] /Count {len(pages)} >>".encode())
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

    for page_index, page_lines in enumerate(pages):
        cid = content_ids[page_index]
        page_obj = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {width} {height}] "
            f"/Resources << /Font << /F1 3 0 R >> >> /Contents {cid} 0 R >>"
        ).encode()
        commands = ["BT", "/F1 10 Tf", f"{margin_x} {start_y} Td"]
        for i, line in enumerate(page_lines):
            if i:
                commands.append(f"0 -{line_height} Td")
            commands.append(f"({pdf_escape(line)}) Tj")
        commands.append("ET")
        stream = "\\n".join(commands).encode("latin-1")
        content_obj = f"<< /Length {len(stream)} >>\\nstream\\n".encode() + stream + b"\\nendstream"
        objects.append(page_obj)
        objects.append(content_obj)

    out = bytearray(b"%PDF-1.4\\n%PDFGEN\\n")
    offsets = [0]
    for obj_id, obj in enumerate(objects, start=1):
        offsets.append(len(out))
        out.extend(f"{obj_id} 0 obj\\n".encode())
        out.extend(obj)
        out.extend(b"\\nendobj\\n")

    xref_offset = len(out)
    out.extend(f"xref\\n0 {len(objects)+1}\\n".encode())
    out.extend(b"0000000000 65535 f \\n")
    for offset in offsets[1:]:
        out.extend(f"{offset:010d} 00000 n \\n".encode())
    out.extend(
        f"trailer\\n<< /Size {len(objects)+1} /Root 1 0 R >>\\nstartxref\\n{xref_offset}\\n%%EOF\\n".encode()
    )
    return bytes(out)


if __name__ == "__main__":
    lines = [
        "PROYECTO DE SOFTWARE - ACTIVIDAD 6",
        "AgroVision 3.1 - Entrega final y manual tecnico",
        "Corporacion Universitaria Iberoamericana - Ingenieria de Software",
        "",
    ] + clean_markdown(SOURCE.read_text(encoding="utf-8"))
    OUTPUT.write_bytes(build_pdf(lines))
    print(f"PDF generado: {OUTPUT}")
