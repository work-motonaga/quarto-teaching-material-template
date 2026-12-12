# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow"]
# ///
"""PNG に再編集可能な注釈を付けるための .drawio.png 変換ツール。

    uv run scripts/annotate.py prepare image.png         # -> image.original.png, image.drawio.png
  (draw.io Desktop で image.drawio.png を開いて注釈を追加・保存)
    uv run scripts/annotate.py init image.png            # -> image.drawio.png
  uv run scripts/annotate.py check image.drawio.png --ref image.png
"""

from __future__ import annotations

import argparse
import base64
import io
import struct
import sys
import urllib.parse
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

from PIL import Image

PNG_SIG = b"\x89PNG\r\n\x1a\n"
DIAGRAM_KEYS = {b"mxfile", b"mxGraphModel"}
BG_CELL_ID = "background-image"


def read_chunks(data: bytes) -> list[tuple[bytes, bytes, bytes]]:
    """(チャンク種別、データ、チャンク全体のバイト列) の一覧を返す。"""
    if not data.startswith(PNG_SIG):
        raise ValueError("PNG ファイルではありません")
    chunks = []
    pos = len(PNG_SIG)
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos : pos + 4])
        ctype = data[pos + 4 : pos + 8]
        chunks.append((ctype, data[pos + 8 : pos + 8 + length], data[pos : pos + 12 + length]))
        pos += 12 + length
    return chunks


def is_diagram_chunk(ctype: bytes, payload: bytes) -> bool:
    return ctype in (b"tEXt", b"zTXt", b"iTXt") and payload.split(b"\0", 1)[0] in DIAGRAM_KEYS


def make_chunk(ctype: bytes, payload: bytes) -> bytes:
    return struct.pack(">I", len(payload)) + ctype + payload + struct.pack(">I", zlib.crc32(ctype + payload))


def with_diagram(png: bytes, diagram_raw: list[bytes]) -> bytes:
    """PNG 内の draw.io データを置き換える。draw.io は最初の IDAT より後のメタデータを読み込まない。"""
    out = bytearray(PNG_SIG)
    for ctype, payload, raw in read_chunks(png):
        if is_diagram_chunk(ctype, payload):
            continue
        out += raw
        if ctype == b"IHDR":
            out += b"".join(diagram_raw)
    return bytes(out)


def encode_diagram_chunk(xml: str) -> bytes:
    body = zlib.compress(urllib.parse.quote(xml, safe="").encode("ascii"))
    return make_chunk(b"zTXt", b"mxGraphModel\0\0" + body)


def diagram_chunks(data: bytes) -> list[bytes]:
    return [raw for ctype, payload, raw in read_chunks(data) if is_diagram_chunk(ctype, payload)]


def extract_xml(data: bytes) -> str:
    for ctype, payload, _ in read_chunks(data):
        if not is_diagram_chunk(ctype, payload):
            continue
        rest = payload.split(b"\0", 1)[1]
        if ctype == b"tEXt":
            text = rest.decode("latin-1")
        elif ctype == b"zTXt":
            text = zlib.decompress(rest[1:]).decode("latin-1")
        else:
            flag, body = rest[0], rest[2:].split(b"\0", 2)[2]
            text = (zlib.decompress(body) if flag else body).decode("utf-8")
        return decompress_diagrams(urllib.parse.unquote(text))
    raise ValueError("PNG に draw.io の図データがありません")


def decompress_diagrams(xml: str) -> str:
    """draw.io の圧縮された <diagram> 本文 (base64 + raw deflate + URLエンコード) を展開する。"""
    root = ET.fromstring(xml)
    if root.tag == "mxGraphModel":
        return xml
    for diagram in root.iter("diagram"):
        body = (diagram.text or "").strip()
        if body and len(diagram) == 0:
            raw = zlib.decompress(base64.b64decode(body), -15)
            diagram.text = None
            diagram.append(ET.fromstring(urllib.parse.unquote(raw.decode("utf-8"))))
    return ET.tostring(root, encoding="unicode")


def find_background(root: ET.Element) -> tuple[ET.Element, ET.Element]:
    """最初のページの graph root 要素と背景セルを返す。"""
    graph_root = root.find(".//mxGraphModel/root") if root.tag != "mxGraphModel" else root.find("root")
    for cell in graph_root.iter("mxCell"):
        if cell.get("id") == BG_CELL_ID:
            return graph_root, cell
    raise ValueError("背景画像セルがありません (init で作成したファイルか確認してください)")


def background_png(cell: ET.Element) -> bytes:
    for part in cell.get("style", "").split(";"):
        if part.startswith("image=data:image/png,"):
            return base64.b64decode(part.split(",", 1)[1])
    raise ValueError("背景画像データがありません")


def build_xml(png: bytes, w: int, h: int) -> str:
    b64 = base64.b64encode(png).decode("ascii")
    # draw.io の style はセミコロン区切りのため、データURIにはカンマのみを使う。
    style = f"shape=image;image=data:image/png,{b64};imageAspect=0;locked=1;"
    mxfile = ET.Element("mxfile", host="annotate.py")
    diagram = ET.SubElement(mxfile, "diagram", id="page-1", name="Page-1")
    model = ET.SubElement(diagram, "mxGraphModel", grid="0", page="0", pageWidth=str(w), pageHeight=str(h))
    root = ET.SubElement(model, "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")
    cell = ET.SubElement(root, "mxCell", id=BG_CELL_ID, value="", style=style, vertex="1", parent="1")
    ET.SubElement(cell, "mxGeometry", x="0", y="0", width=str(w), height=str(h), **{"as": "geometry"})
    return ET.tostring(mxfile, encoding="unicode")


def create_drawio_png(src: Path) -> tuple[bytes, bytes, int, int]:
    png = src.read_bytes()
    with Image.open(io.BytesIO(png)) as im:
        if im.format != "PNG":
            raise ValueError(f"PNG ファイルではありません: {src}")
        w, h = im.size
    drawio_png = with_diagram(png, [encode_diagram_chunk(build_xml(png, w, h))])
    return png, drawio_png, w, h


def cmd_init(args: argparse.Namespace) -> None:
    src = Path(args.image)
    dst = Path(args.output) if args.output else src.with_name(src.stem + ".drawio.png")
    if dst.exists() and not args.force:
        sys.exit(f"{dst} は既に存在します (--force を指定すると上書きします)")
    _, drawio_png, w, h = create_drawio_png(src)
    dst.write_bytes(drawio_png)
    print(f"作成しました: {dst} ({w}x{h})")


def cmd_prepare(args: argparse.Namespace) -> None:
    src = Path(args.image)
    backup = src.with_name(src.stem + ".original.png")
    dst = src.with_name(src.stem + ".drawio.png")
    existing = [path for path in (backup, dst) if path.exists()]
    if existing and not args.force:
        sys.exit(f"既に存在します: {', '.join(map(str, existing))} (--force を指定すると上書きします)")

    try:
        png, drawio_png, w, h = create_drawio_png(src)
    except (OSError, ValueError) as error:
        sys.exit(str(error))

    backup.write_bytes(png)
    dst.write_bytes(drawio_png)
    print(f"バックアップしました: {backup}")
    print(f"編集用 PNG を作成しました: {dst} ({w}x{h})")


def cmd_check(args: argparse.Namespace) -> None:
    data = Path(args.drawio_png).read_bytes()
    ok = True
    if not diagram_chunks(data):
        print("NG: draw.io の図データがありません")
        ok = False
    with Image.open(io.BytesIO(data)) as im:
        size = im.size
    if args.ref:
        with Image.open(args.ref) as ref:
            expected = ref.size
    else:
        expected = Image.open(io.BytesIO(background_png(find_background(ET.fromstring(extract_xml(data)))[1]))).size
    if size != expected:
        print(f"NG: サイズが一致しません {size} != {expected}")
        ok = False
    print("OK" if ok else "FAILED", f"{size[0]}x{size[1]}")
    sys.exit(0 if ok else 1)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(required=True)

    s = sub.add_parser("init", help="PNG から編集用 PNG を作成")
    s.add_argument("image", help="元の PNG")
    s.add_argument("-o", "--output", help="出力先 (既定: .drawio.png を付加)")
    s.add_argument("--force", action="store_true", help="既存の出力ファイルを上書き")
    s.set_defaults(func=cmd_init)

    s = sub.add_parser("prepare", help="元 PNG をバックアップして編集用 PNG を作成")
    s.add_argument("image", help="元の PNG")
    s.add_argument("--force", action="store_true", help="既存のバックアップと出力を上書き")
    s.set_defaults(func=cmd_prepare)

    s = sub.add_parser("check", help="画像サイズと埋め込み図データを確認")
    s.add_argument("drawio_png", help="確認する PNG")
    s.add_argument("--ref", help="サイズ比較に使う元画像")
    s.set_defaults(func=cmd_check)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()