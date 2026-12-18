"""PSD dari Photoshop versi baru untuk After Effects 2019.

Photoshop menulis blok "cinf" (info compositor) di ujung bagian layer & mask file PSD, dan isinya berubah dari
versi ke versi (psVersion sejak Photoshop 2020, enableCompCoreThreads sejak 2021, beberapa kunci dihapus sejak
2024). Pustaka Photoshop di After Effects 2019 gagal membaca file seperti itu ("The Photoshop Library operation
failed"), baik diimpor sebagai footage maupun sebagai comp. Diuji di After Effects 2019 (16.1) dengan PSD dari
Photoshop 2026: tanpa blok "cinf" file yang sama terbaca dengan semua layer-nya, sedangkan blok baru lain (CAI,
OCIO, GenI) tidak masalah.

Salinan tanpa blok "cinf" berisi layer, gambar dan data lain yang sama persis; Photoshop menulis blok itu
lagi saat file disimpan. File asli tidak diubah.
"""

from __future__ import annotations

import os
import shutil
import struct
from pathlib import Path
from typing import BinaryIO, List, Optional, Tuple

#: Blok di ujung bagian layer & mask yang tidak terbaca After Effects 2019.
UNREADABLE = (b"cinf",)

_SIGS = (b"8BIM", b"8B64")
_COPY = 8 * 1024 * 1024


class PsdError(Exception):
    """File bukan PSD yang bisa diperiksa (rusak, PSB, atau tidak lengkap)."""


def _u32(f: BinaryIO) -> int:
    raw = f.read(4)
    if len(raw) != 4:
        raise PsdError("file terpotong")
    return struct.unpack(">I", raw)[0]


def _layout(f: BinaryIO) -> Tuple[int, int, int, bytes]:
    """(posisi panjang bagian layer & mask, posisi ujung layer info + global mask, ujung bagian, isi ujung).

    Hanya PSD versi 1 (PSB tidak diperiksa)."""
    f.seek(0, os.SEEK_END)
    size = f.tell()
    f.seek(0)
    head = f.read(26)
    if len(head) != 26 or head[:4] != b"8BPS":
        raise PsdError("bukan file PSD")
    if struct.unpack(">H", head[4:6])[0] != 1:
        raise PsdError("PSB (bukan PSD versi 1)")
    pos = 26
    for _part in ("color mode", "image resources"):
        f.seek(pos)
        pos += 4 + _u32(f)
    lm_pos = pos
    f.seek(lm_pos)
    lm_end = lm_pos + 4 + _u32(f)
    li_end = lm_pos + 8 + _u32(f)
    f.seek(li_end)
    tail_start = li_end + 4 + _u32(f)
    if not lm_pos < li_end <= tail_start <= lm_end <= size:
        raise PsdError("panjang bagian layer tidak cocok")
    f.seek(tail_start)
    return lm_pos, tail_start, lm_end, f.read(lm_end - tail_start)


def _blocks(tail: bytes) -> List[Tuple[bytes, int, int]]:
    """Blok info tambahan di ujung bagian layer & mask: (kunci, awal, akhir termasuk isian)."""
    out: List[Tuple[bytes, int, int]] = []
    p = 0
    while p + 12 <= len(tail):
        if tail[p:p + 4] not in _SIGS:
            raise PsdError("blok tidak dikenal di ujung bagian layer")
        key = tail[p + 4:p + 8]
        end = p + 12 + struct.unpack(">I", tail[p + 8:p + 12])[0]
        if end > len(tail):
            raise PsdError("blok %r melewati ujung bagian layer" % key)
        # Photoshop mengisi nol sampai kelipatan 2 atau 4 (Photoshop 2026: 4, panjangnya tetap ganjil).
        nxt = end
        while nxt < len(tail) and nxt - end < 3 and tail[nxt:nxt + 4] not in _SIGS and tail[nxt] == 0:
            nxt += 1
        out.append((key, p, nxt))
        p = nxt
    if any(tail[p:]):
        raise PsdError("sisa data di ujung bagian layer")
    return out


def unreadable_blocks(path: os.PathLike) -> List[str]:
    """Nama blok yang membuat After Effects 2019 gagal membaca file ini ([] bila tidak ada).

    PsdError bila file bukan PSD versi 1 atau susunannya tidak bisa diikuti."""
    with open(path, "rb") as f:
        tail = _layout(f)[3]
    return [key.decode("latin-1") for key, _a, _b in _blocks(tail) if key in UNREADABLE]


def write_readable_copy(src: os.PathLike, dst: os.PathLike) -> int:
    """Tulis salinan `src` tanpa blok yang tidak terbaca After Effects 2019. Mengembalikan jumlah byte yang
    dibuang (0: salinannya sama persis). File ditulis lewat file sementara lalu diganti namanya."""
    src, dst = Path(src), Path(dst)
    tmp = dst.with_name(dst.name + ".tmp")
    dst.parent.mkdir(parents=True, exist_ok=True)
    with open(src, "rb") as f:
        lm_pos, tail_start, lm_end, tail = _layout(f)
        keep = b"".join(tail[a:b] for key, a, b in _blocks(tail) if key not in UNREADABLE)
        removed = len(tail) - len(keep)
        try:
            with open(tmp, "wb") as out:
                f.seek(0)
                _copy(f, out, lm_pos)
                out.write(struct.pack(">I", lm_end - lm_pos - 4 - removed))
                f.seek(lm_pos + 4)
                _copy(f, out, tail_start - lm_pos - 4)
                out.write(keep)
                f.seek(lm_end)
                shutil.copyfileobj(f, out, _COPY)
            os.replace(tmp, dst)
        finally:
            if tmp.exists():
                tmp.unlink()
    return removed


def _copy(f: BinaryIO, out: BinaryIO, n: int) -> None:
    while n > 0:
        chunk = f.read(min(_COPY, n))
        if not chunk:
            raise PsdError("file terpotong")
        out.write(chunk)
        n -= len(chunk)


def readable_copy_needed(path: os.PathLike) -> Optional[bool]:
    """True: perlu salinan untuk AE 2019; False: tidak perlu; None: tidak bisa diperiksa."""
    try:
        return bool(unreadable_blocks(path))
    except (OSError, PsdError):
        return None
