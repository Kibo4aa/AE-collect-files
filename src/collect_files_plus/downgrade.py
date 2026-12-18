"""Turunkan project After Effects ke versi yang lebih lama (2025 sampai 2019), tanpa After Effects.

After Effects hanya bisa menyimpan mundur dua versi (File > Save As > Save a Copy As), dan versi
lamanya sudah tidak bisa diunduh lagi. Modul ini menyusun ulang isi file .aep (RIFX) secara langsung,
mengikuti apa yang ditulis versi tujuan:

- penanda versi (chunk `head` dan `svap`) diganti dengan milik versi tujuan (`TARGETS`);
- sebelum AE 2023 data setiap layer (`ldta`) 160 byte: sejak AE 2023 ada id layer track matte di
  akhirnya, dan versi lama menolak data yang lebih panjang ("chunk in file too big");
- bagian yang belum ditulis versi tujuan dibuang, mis. untuk AE 2019: `mrid`, colour management
  project (`pcms`, `PwCs`, `pdvc`), id item (`iide`, `idpc`), `comr`, layer tampilan bawaan comp
  (`DLay`), `ppSn`, grup Source Options di setiap layer, dan colour management footage di `CLRS`.

Susunan item, comp, layer, efek, keyframe dan teks tidak diubah. Fitur yang belum ada di versi tujuan
diabaikan:

- grup yang tidak dikenal (mis. Taper / Wave di stroke shape, AE 2020) tetap ada di file dan dilewati;
- sebelum AE 2023: track matte dari layer yang bukan tepat di atasnya dilepas (versi lama selalu
  memakai layer di atasnya sebagai matte, jadi hasilnya akan salah kalau dibiarkan);
- sebelum AE 2024: renderer Advanced 3D jadi Classic 3D, environment light jadi ambient light, layer
  model 3D jadi shape layer kosong;
- sebelum AE 2026: layer parametric mesh jadi shape layer kosong (tetap di urutan, nama, waktu dan
  parent-nya; tanpa ini AE 2019 crash).

Semua itu dicatat di `Downgraded.ignored`. Setelah ditulis, hasilnya dibaca ulang dengan py_aep dan
dibandingkan dengan aslinya (item, comp, layer, efek). Diuji dengan membukanya di After Effects 2019.
"""

from __future__ import annotations

import json
import os
import struct
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Set, Tuple

from .i18n import _

ProgressFn = Callable[[str], None]


def _word(major: int, minor: int, build: int, bugfix: int = 0) -> bytes:
    """Kata versi di `head` byte 4-7 dan `svap` (susunan PF_Version; 12 = Windows, 3 = rilis)."""
    w = ((major >> 3) << 26) | (12 << 22) | ((major & 7) << 19) | (minor << 15) | (bugfix << 11) | (3 << 9) | build
    return struct.pack(">I", w)


@dataclass(frozen=True)
class Target:
    """Versi tujuan: tahun, versi utama, dan penanda format yang ditulis After Effects untuk versi itu."""
    year: int
    major: int
    fmt: int                 # head byte 1: AE membuka file dengan format <= miliknya
    sub: int                 # head byte 3
    word: bytes              # head byte 4-7 dan svap

    @property
    def label(self) -> str:
        return "After Effects %d" % self.year


#: Versi tujuan, dari yang terbaru. Penanda AE 2019 dari file asli AE 2019 (16.0.0 build 235).
TARGETS: Tuple[Target, ...] = (
    Target(2025, 25, 96, 9, _word(25, 0, 50)),
    Target(2024, 24, 95, 6, _word(24, 0, 55)),
    Target(2023, 23, 94, 9, _word(23, 0, 59)),
    Target(2022, 22, 93, 43, _word(22, 0, 111)),
    Target(2021, 18, 93, 29, _word(18, 0, 39)),
    Target(2020, 17, 93, 22, _word(17, 0, 557)),
    Target(2019, 16, 93, 4, bytes.fromhex("0b0006eb")),
)
YEARS: Tuple[int, ...] = tuple(t.year for t in TARGETS)
DEFAULT_YEAR = 2019
NEWEST_FORMAT = 97                                 # After Effects 2026
#: tahun rilis per versi utama (AE 16-18 = 2019-2021, setelah itu versi = tahun - 2000)
_YEAR_OF = {16: 2019, 17: 2020, 18: 2021}

# kompatibilitas: nama lama (1.6.0)
FORMAT_2019, SUBVERSION_2019, WORD_2019 = 93, 4, bytes.fromhex("0b0006eb")


def target(year: int) -> Target:
    for t in TARGETS:
        if t.year == int(year):
            return t
    raise DowngradeError(_("Versi tujuan tidak dikenal: %s") % year)


def year_of(major: int) -> int:
    return _YEAR_OF.get(major, 2000 + major if major >= 22 else 2019 if major > 15 else 2018)


_OPAQUE_LISTS = {b"btdk"}                          # LIST yang isinya teks, bukan chunk
_CLRS_KEEP = {b"epid", b"apid", b"linl", b"embp", b"ipws", b"dcui", b"prgb"}   # isi CLRS sebelum AE 2023
_VIEWER_LISTS = {b"DLay", b"SLay", b"CLay"}        # layer tampilan (viewer) di setiap comp
_SOURCE_OPTIONS = b"ADBE Source Options Group"
_STROKE_GROUPS = {b"ADBE Vector Stroke Taper": "taper", b"ADBE Vector Stroke Wave": "wave"}
_ADVANCED_3D = b"ADBE Calder"
#: renderer Classic 3D persis seperti yang ditulis AE 2019-2026 (prin: 4 + nama 48 + label 52 byte; prda bawaan)
_CLASSIC_3D_PRIN = (b"\0" * 4 + b"ADBE Escher".ljust(48, b"\0") + b"Classic 3D".ljust(52, b"\0"))
_CLASSIC_3D_PRDA = bytes.fromhex("000000010000000000000000")
#: ldta: byte 107 = jenis track matte, 131 = jenis layer, 139 = jenis lampu / mesh, 160-163 = id layer matte (AE 2023+)
_MATTE_TYPE, _LAYER_TYPE, _LIGHT_MESH, _MATTE_ID = 107, 131, 139, 160
_LIGHT_LAYER, _SHAPE_LAYER, _MODEL_LAYER, _MESH_LAYER = 1, 4, 5, 7
_AMBIENT, _ENVIRONMENT = 3, 4
_MODEL_SOURCE = b"LDOM"          # sspc byte 22-25: footage model 3D (.fbx, .glb, .gltf, .obj)
#: perbaikan untuk jenis layer yang belum ada di versi tujuan (bisa dimatikan untuk pengujian)
FIXES = {"environment light": True, "mesh": True, "model": True}


@dataclass(frozen=True)
class _Plan:
    """Apa yang harus diubah untuk satu versi tujuan (versi utama = `major`)."""
    major: int

    @property
    def drop_mrid(self) -> bool:            # id folder Media Replacement: dibaca sejak AE 2020 (93.22)
        return self.major < 17

    @property
    def drop_pcms(self) -> bool:            # colour management project: ditulis sejak AE 2022
        return self.major < 22

    @property
    def drop_pwcs(self) -> bool:            # ruang warna kerja (ICC) di PwCs: tidak ada di AE 22.1
        return self.major < 23

    @property
    def drop_pdvc(self) -> bool:
        return self.major < 23

    @property
    def utf8_code_page(self) -> bool:       # code page UTF-8 di nnhd: baru AE 2026 (Windows)
        return self.major < 26

    @property
    def drop_item_ids(self) -> bool:        # iide, idpc, comr, DLay, ppSn, Source Options: ada di AE 2022
        return self.major < 22

    @property
    def old_clrs(self) -> bool:             # colour management footage di CLRS (Mcsp, ocsp, hdrm, ...)
        return self.major < 23

    @property
    def short_layers(self) -> bool:         # ldta 160 byte, tanpa id layer track matte
        return self.major < 23

    @property
    def viewer_tail(self) -> bool:          # 1 / 102.047 di byte 148-159 layer viewer: baru AE 2026
        return self.major < 26

    @property
    def mesh(self) -> bool:                 # parametric mesh: AE 2026
        return self.major < 26

    @property
    def advanced_3d(self) -> bool:          # Advanced 3D, environment light, model 3D: AE 2024
        return self.major < 24

    @property
    def taper(self) -> bool:                # Taper / Wave stroke shape: AE 2020
        return self.major < 17

    @property
    def psd_copy(self) -> bool:             # info compositor (cinf) PSD Photoshop baru tidak terbaca AE 2019
        return self.major < 17


class DowngradeError(Exception):
    """Project tidak bisa / tidak perlu diturunkan (pesannya untuk pengguna)."""


@dataclass
class Downgraded:
    src: Path
    dst: Path
    from_version: str                                   # mis. "25.6"
    comps: int = 0
    layers: int = 0
    changes: Dict[str, int] = field(default_factory=dict)
    ignored: List[str] = field(default_factory=list)    # fitur yang diabaikan di versi tujuan
    mismatches: List[str] = field(default_factory=list)  # beda susunan setelah dibaca ulang (harus kosong)
    year: int = DEFAULT_YEAR                            # versi tujuan
    psd_copies: List[Tuple[str, Path]] = field(default_factory=list)   # (PSD asli, salinan yang dipakai)
    psd_missing: List[str] = field(default_factory=list)     # PSD yang tidak ditemukan (tidak bisa disalin)
    psd_unchecked: List[str] = field(default_factory=list)   # PSD yang tidak bisa diperiksa (PSB, rusak)

    @property
    def ok(self) -> bool:
        return not self.mismatches


# --------------------------------------------------------------- RIFX tree

class _Chunk:
    __slots__ = ("cid", "ltype", "body", "kids")

    def __init__(self, cid: bytes, ltype: Optional[bytes] = None, body: bytes = b"",
                 kids: Optional[List["_Chunk"]] = None) -> None:
        self.cid, self.ltype, self.body, self.kids = cid, ltype, body, kids

    def is_list(self, ltype: Optional[bytes] = None) -> bool:
        return self.cid == b"LIST" and self.kids is not None and (ltype is None or self.ltype == ltype)


def _parse(buf: bytes, start: int, end: int, depth: int = 0) -> List[_Chunk]:
    out, pos = [], start
    while pos + 8 <= end:
        cid = buf[pos:pos + 4]
        size = struct.unpack(">I", buf[pos + 4:pos + 8])[0]
        body = pos + 8
        if body + size > end:
            raise DowngradeError(_("File .aep rusak atau tidak lengkap."))
        if cid == b"LIST" and size >= 4:
            ltype = buf[body:body + 4]
            if ltype in _OPAQUE_LISTS or depth > 64:
                out.append(_Chunk(cid, ltype, buf[body + 4:body + size], None))
            else:
                out.append(_Chunk(cid, ltype, b"", _parse(buf, body + 4, body + size, depth + 1)))
        else:
            out.append(_Chunk(cid, None, buf[body:body + size], None))
        pos = body + size + (size & 1)
    return out


def _write(chunks: Sequence[_Chunk]) -> bytes:
    parts = []
    for c in chunks:
        if c.cid == b"LIST" and c.ltype is not None:
            inner = c.ltype + (c.body if c.kids is None else _write(c.kids))
        else:
            inner = c.body
        parts.append(c.cid + struct.pack(">I", len(inner)) + inner + (b"\0" if len(inner) & 1 else b""))
    return b"".join(parts)


def _load(data: bytes) -> Tuple[List[_Chunk], bytes]:
    if data[:4] != b"RIFX" or data[8:12] != b"Egg!":
        raise DowngradeError(_("Ini bukan file project After Effects (.aep)."))
    end = min(len(data), 8 + struct.unpack(">I", data[4:8])[0])
    return _parse(data, 12, end), data[end:]


def _dump(chunks: Sequence[_Chunk], trailer: bytes) -> bytes:
    inner = b"Egg!" + _write(chunks)
    return b"RIFX" + struct.pack(">I", len(inner)) + inner + trailer


def _walk(chunks: Sequence[_Chunk]):
    for c in chunks:
        yield c
        if c.kids is not None:
            yield from _walk(c.kids)


def _match_name(c: _Chunk) -> bytes:
    return c.body.split(b"\0")[0]


def _text(c: Optional[_Chunk]) -> str:
    return c.body.decode("utf-8", "replace") if c is not None else ""


def _first(chunks: Sequence[_Chunk], cid: bytes) -> Optional[_Chunk]:
    return next((k for k in chunks if k.cid == cid), None)



# --------------------------------------------------------------- version

def read_version(data: bytes) -> Tuple[int, int, str]:
    """(format, subversion, "25.6") dari chunk `head` sebuah .aep."""
    fmt, sub, major, minor = _head_info(data)
    return fmt, sub, "%d.%d" % (major, minor)


def _head_info(data: bytes) -> Tuple[int, int, int, int]:
    """(format, subversion, versi utama, versi minor) dari chunk `head`."""
    if data[:4] != b"RIFX" or data[8:12] != b"Egg!":
        raise DowngradeError(_("Ini bukan file project After Effects (.aep)."))
    pos = 12
    while pos + 8 <= len(data) and pos < 4096:
        cid = data[pos:pos + 4]
        size = struct.unpack(">I", data[pos + 4:pos + 8])[0]
        if cid == b"head" and size >= 8:
            h = data[pos + 8:pos + 16]
            w = struct.unpack(">I", h[4:8])[0]
            major = (((w >> 26) & 0xF) << 3) | ((w >> 19) & 0x7)
            minor = (w >> 15) & 0xF
            return h[1], h[3], major, minor
        pos += 8 + size + (size & 1)
    raise DowngradeError(_("Versi project tidak terbaca."))


def psd_folder(dst: Path) -> Path:
    """Folder salinan PSD untuk project hasil `dst` (di sebelahnya): "<nama>_AE2019 PSD"."""
    return dst.with_name(dst.stem + " PSD")


def _copy_psds(paths: Sequence[str], folder: Path, progress: Optional[ProgressFn], year: int):
    """Salin PSD yang tidak terbaca After Effects `year` ke `folder` (tanpa blok yang bermasalah).

    Mengembalikan ({path asli: path salinan}, [(asli, salinan)], [tidak ditemukan], [tidak bisa diperiksa])."""
    from . import psdfix

    relink: Dict[str, str] = {}
    copies: List[Tuple[str, Path]] = []
    missing: List[str] = []
    unchecked: List[str] = []
    used: Set[str] = set()
    for i, path in enumerate(paths, 1):
        src = Path(path)
        if not src.is_file():
            missing.append(path)
            continue
        need = psdfix.readable_copy_needed(src)
        if need is None:
            unchecked.append(path)
            continue
        if not need:
            continue
        name, n = src.name, 2
        while name.lower() in used:
            name = "%s (%d)%s" % (src.stem, n, src.suffix)
            n += 1
        used.add(name.lower())
        dst = folder / name
        if progress:
            progress(_("Menyalin PSD untuk After Effects %d (%d/%d): %s") % (year, i, len(paths), src.name))
        try:
            psdfix.write_readable_copy(src, dst)
        except (OSError, psdfix.PsdError):
            unchecked.append(path)
            continue
        relink[path] = str(dst)
        copies.append((path, dst))
    return relink, copies, missing, unchecked


def default_name(src: Path, year: int = DEFAULT_YEAR) -> str:
    return "%s_AE%d.aep" % (Path(src).stem, int(year))


# --------------------------------------------------------------- what the older version ignores

def _ignored(chunks: Sequence[_Chunk], plan: Optional[_Plan] = None) -> List[str]:
    """Fitur di project ini yang belum ada di versi tujuan (dibaca sebelum dikonversi)."""
    plan = plan or _Plan(16)
    models = _model_items(chunks)
    used = {"taper": 0, "wave": 0}
    mattes: List[str] = []
    calder: List[str] = []
    newer: Dict[str, List[str]] = {"model": [], "mesh": [], "env": []}

    def visit(seq: Sequence[_Chunk]) -> None:
        for i, c in enumerate(seq):
            if c.cid == b"tdmn" and i + 1 < len(seq) and seq[i + 1].is_list():
                kind = _STROKE_GROUPS.get(_match_name(c))
                if kind and any(k.is_list(b"tdbs") for k in seq[i + 1].kids):   # ada nilai bukan bawaan
                    used[kind] += 1
            if c.is_list(b"Item"):
                visit_item(c)
            elif c.kids is not None:
                visit(c.kids)

    def visit_item(item: _Chunk) -> None:
        name = _text(_first(item.kids, b"Utf8"))
        layers = [k for k in item.kids if k.is_list(b"Layr")]
        prev_id = None
        for number, layer in enumerate(layers, 1):
            ld = _first(layer.kids, b"ldta")
            if ld is None or len(ld.body) < 108:
                continue
            lid = struct.unpack(">I", ld.body[0:4])[0]
            own = _layer_name(layer, ld.body)
            label = _("%s, layer %d") % (name, number) + (" (%s)" % own if own else "")
            if plan.short_layers and _loose_matte(ld.body, prev_id):
                mattes.append(label)
            kind = _newer_layer(ld.body, models, plan)
            if kind:
                newer[kind].append(label)
            prev_id = lid
        renderer = next((k for k in item.kids if k.is_list(b"PRin")), None)   # milik comp ini saja
        prin = _first(renderer.kids, b"prin") if renderer is not None else None
        if plan.advanced_3d and prin is not None and _ADVANCED_3D in prin.body[:52]:
            calder.append(name)
        visit(item.kids)

    visit(chunks)
    notes = []
    if not plan.taper:
        used = {"taper": 0, "wave": 0}
    if used["taper"]:
        notes.append(_("Taper di %d stroke shape (fitur AE 2020): diabaikan, garis tampil rata.") % used["taper"])
    if used["wave"]:
        notes.append(_("Wave di %d stroke shape (fitur AE 2020): diabaikan.") % used["wave"])
    if mattes:
        notes.append(_("Track matte dari layer yang tidak tepat di atasnya (fitur AE 2023) di %d layer: matte-nya "
                       "dilepas, layer tampil tanpa matte. %s") % (len(mattes), _examples(mattes)))
    if newer["model"]:
        notes.append(_("Layer model 3D (fitur AE 2024), %d layer: jadi shape layer kosong, tidak terlihat. %s")
                     % (len(newer["model"]), _examples(newer["model"])))
    if newer["mesh"]:
        notes.append(_("Layer parametric mesh (fitur AE 2026), %d layer: jadi shape layer kosong, tidak terlihat. %s")
                     % (len(newer["mesh"]), _examples(newer["mesh"])))
    if newer["env"]:
        notes.append(_("Environment light (fitur AE 2024), %d layer: jadi ambient light. %s")
                     % (len(newer["env"]), _examples(newer["env"])))
    if calder:
        notes.append(_("Renderer Advanced 3D (fitur AE 2024) di %d comp: diganti Classic 3D. %s")
                     % (len(calder), _examples(calder)))
    return notes


def _loose_matte(ldta: bytes, above_id: Optional[int]) -> bool:
    """Track matte yang diambil dari layer selain layer tepat di atasnya (baru ada sejak AE 2023).
    AE 2019 selalu memakai layer di atasnya sebagai matte, jadi matte seperti ini harus dilepas."""
    if len(ldta) < _MATTE_ID + 4 or not ldta[_MATTE_TYPE]:
        return False
    matte = struct.unpack(">I", ldta[_MATTE_ID:_MATTE_ID + 4])[0]
    return matte != 0 and matte != above_id


def _layer_name(layer: _Chunk, ldta: bytes) -> str:
    """Nama layer yang diketik sendiri ("" kalau layer memakai nama source-nya)."""
    own = _text(_first(layer.kids, b"Utf8"))
    if own or len(ldta) < 96:
        return own
    return ldta[64:96].split(b"\0")[0].decode("utf-8", "replace")


def _newer_layer(ldta: bytes, models: Set[int], plan: Optional[_Plan] = None) -> str:
    """Jenis layer yang belum ada di versi tujuan ("" kalau bukan / kalau versi tujuan sudah punya)."""
    plan = plan or _Plan(16)
    if len(ldta) < 140:
        return ""
    layer_type, sub = ldta[_LAYER_TYPE], ldta[_LIGHT_MESH]
    if plan.advanced_3d and (layer_type == _MODEL_LAYER
                             or (layer_type == 0 and struct.unpack(">I", ldta[40:44])[0] in models)):
        return "model"
    if plan.mesh and layer_type == _MESH_LAYER:
        return "mesh"
    if plan.advanced_3d and layer_type == _LIGHT_LAYER and sub == _ENVIRONMENT:
        return "env"
    return ""


def _item_id(item: _Chunk) -> Optional[int]:
    idta = _first(item.kids, b"idta")
    return struct.unpack(">I", idta.body[16:20])[0] if idta is not None and len(idta.body) >= 20 else None


def _model_items(chunks: Sequence[_Chunk]) -> Set[int]:
    """Id footage model 3D (AE 2024+): AE 2019 tidak bisa membacanya."""
    ids = set()
    for c in _walk(chunks):
        if c.is_list(b"Item") and any(k.cid == b"sspc" and k.body[22:26] == _MODEL_SOURCE for k in _walk(c.kids)):
            iid = _item_id(c)
            if iid is not None:
                ids.add(iid)
    return ids


def _comp_layers(chunks: Sequence[_Chunk]):
    """(id comp, nomor layer, LIST:Layr) untuk setiap layer di setiap comp."""
    for c in _walk(chunks):
        if c.is_list(b"Item"):
            cid = _item_id(c)
            for number, layer in enumerate((k for k in c.kids if k.is_list(b"Layr")), 1):
                yield cid, number, layer


def _examples(names: Sequence[str], limit: int = 3) -> str:
    shown = ", ".join(names[:limit])
    return shown + (_(" (+%d lagi)") % (len(names) - limit) if len(names) > limit else "")


# --------------------------------------------------------------- conversion

def _alas(c: _Chunk) -> Dict[str, object]:
    try:
        data = json.loads(c.body.decode("utf-8").rstrip("\0"))
    except (UnicodeDecodeError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def psd_footage(chunks: Sequence[_Chunk]) -> List[str]:
    """Path file PSD yang dipakai footage di project (sekali per file, urut kemunculan)."""
    out: List[str] = []
    for c in _walk(chunks):
        if not c.is_list(b"Pin "):
            continue
        sspc = _first(c.kids, b"sspc")
        if sspc is None or sspc.body[22:26] != b"8BPS":
            continue
        for als2 in (k for k in c.kids if k.is_list(b"Als2")):
            alas = _first(als2.kids, b"alas")
            path = _alas(alas).get("fullpath") if alas is not None else None
            if isinstance(path, str) and path and path not in out:
                out.append(path)
    return out


def _relink(chunks: Sequence[_Chunk], relink: Dict[str, str], project_file: Optional[str]) -> int:
    """Ganti path footage (`alas`) sesuai `relink` {path lama: path baru}. Mengembalikan jumlahnya."""
    from py_aep.binary.utils import alas_platform, dump_alas
    from py_aep.resolvers.platform_paths import relative_path_counts

    n = 0
    for c in _walk(chunks):
        if c.cid != b"alas":
            continue
        data = _alas(c)
        new = relink.get(data.get("fullpath")) if data else None   # type: ignore[arg-type]
        if not new:
            continue
        data["fullpath"] = new
        data["platform"] = alas_platform(new)
        counts = (relative_path_counts(project_file, new, target_is_folder=bool(data.get("target_is_folder")))
                  if project_file else (0, 0))
        data["ascendcount_base"], data["ascendcount_target"] = counts
        c.body = dump_alas(data).encode("utf-8")
        n += 1
    return n


def convert(data: bytes, names: Optional[Dict[Tuple[int, int], str]] = None,
            year: int = DEFAULT_YEAR, relink: Optional[Dict[str, str]] = None,
            project_file: Optional[str] = None) -> Tuple[bytes, Dict[str, int]]:
    """Isi .aep -> isi .aep dengan susunan After Effects `year`. Mengembalikan (bytes, ringkasan).

    `names`: nama tampil layer {(id comp, nomor layer): nama} untuk layer model 3D / mesh yang tidak
    punya nama sendiri (mengikuti footage-nya atau nama bawaan): setelah jadi shape layer, nama itu
    ditulis ke layer-nya supaya tetap sama.
    `relink`: {path footage lama: path baru} (salinan PSD untuk AE 2019); `project_file`: path .aep hasil,
    untuk path relatif cadangan yang dipakai AE bila file tidak ada di path lengkapnya."""
    tgt = target(year)
    plan = _Plan(tgt.major)
    chunks, trailer = _load(data)
    changes: Dict[str, int] = {}
    models = _model_items(chunks)

    def count(key: str, n: int = 1) -> None:
        if n:
            changes[key] = changes.get(key, 0) + n

    for c in chunks:
        if c.cid == b"head" and len(c.body) >= 8:
            b = bytearray(c.body)
            b[1], b[3], b[4:8] = tgt.fmt, tgt.sub, tgt.word
            c.body = bytes(b)
        elif c.cid == b"svap" and len(c.body) >= 4:
            c.body = tgt.word + c.body[4:]
        elif (plan.utf8_code_page and c.cid == b"nnhd" and len(c.body) >= 28
              and c.body[26:28] == b"\xfd\xe9"):
            c.body = c.body[:26] + struct.pack(">H", 1252) + c.body[28:]   # AE 2026 Windows: UTF-8 -> 1252

    drop = set()
    drop_with_text = set()                                     # chunk ini diikuti satu Utf8
    if plan.drop_mrid:
        drop.add(b"mrid")
    if plan.drop_pcms:
        drop_with_text.add(b"pcms")
    if plan.drop_pwcs:
        drop_with_text.add(b"PwCs")
    if plan.drop_pdvc:
        drop_with_text.add(b"pdvc")
    top, skip_text = [], False
    for c in chunks:
        if skip_text and c.cid == b"Utf8":
            skip_text = False
            continue
        skip_text = False
        if c.cid in drop:
            count("top")
            continue
        if c.cid in drop_with_text:
            count("top")
            skip_text = True
            continue
        top.append(c)
    chunks[:] = top
    item_drop = {b"iide", b"idpc", b"comr"} if plan.drop_item_ids else set()
    item_drop_lists = {b"DLay"} if plan.drop_item_ids else set()
    fee_drop = {b"ppSn"} if plan.drop_item_ids else set()

    def release_mattes(item: _Chunk) -> None:
        if not plan.short_layers:                              # AE 2023+: matte dari layer mana pun
            return
        above = None
        for layer in (k for k in item.kids if k.is_list(b"Layr")):
            ld = _first(layer.kids, b"ldta")
            if ld is None or len(ld.body) < 4:
                continue
            if _loose_matte(ld.body, above):
                body = bytearray(ld.body)
                body[_MATTE_TYPE] = 0
                ld.body = bytes(body)
                count("track matte")
            above = struct.unpack(">I", ld.body[0:4])[0]

    def new_layer_kinds(comp_id: Optional[int], number: int, layer: _Chunk) -> None:
        """Layer yang jenisnya belum ada di AE 2019 (AE 2019 crash atau error saat membacanya)."""
        ld = _first(layer.kids, b"ldta")
        if ld is None or len(ld.body) < 140:
            return
        body = bytearray(ld.body)
        kind = _newer_layer(ld.body, models, plan)
        if kind == "env" and FIXES["environment light"]:
            body[_LIGHT_MESH] = _AMBIENT                         # cahaya dari segala arah, paling mirip
            count("environment light")
        elif (kind == "model" and FIXES["model"]) or (kind == "mesh" and FIXES["mesh"]):
            body[_LAYER_TYPE], body[_LIGHT_MESH] = _SHAPE_LAYER, 0   # shape layer kosong: tidak terlihat
            body[40:44] = b"\0\0\0\0"                              # shape layer tidak punya source
            count(kind)
            own = _first(layer.kids, b"Utf8")
            shown = (names or {}).get((comp_id, number), "") if comp_id is not None else ""
            if own is not None and not own.body and shown:       # nama dari footage-nya: tulis ke layer
                own.body = shown.encode("utf-8")
        ld.body = bytes(body)

    def fix(seq: List[_Chunk], parent: Optional[_Chunk] = None) -> None:
        for c in seq:
            if c.cid == b"ldta" and plan.viewer_tail and parent is not None and parent.ltype in _VIEWER_LISTS \
                    and len(c.body) >= 160 and c.body[148:160] != b"\0" * 12:
                c.body = c.body[:148] + b"\0" * 12 + c.body[160:]  # AE 2026: 1 / 102.047 di layer viewer
                count("viewer")
            if c.cid == b"ldta" and plan.short_layers and len(c.body) == 164:   # semua record layer
                body = bytearray(c.body[:160])
                if body[40:44] == b"\xff\xff\xff\xff":               # "tanpa source" versi AE 2023+
                    body[40:44] = b"\0\0\0\0"
                c.body = bytes(body)
                count("layers")
            if c.kids is None:
                continue
            if c.ltype == b"Item":
                release_mattes(c)
                comp_id = _item_id(c)
                for number, layer in enumerate((k for k in c.kids if k.is_list(b"Layr")), 1):
                    new_layer_kinds(comp_id, number, layer)
                before = len(c.kids)
                c.kids = [k for k in c.kids
                          if k.cid not in item_drop and not (k.is_list() and k.ltype in item_drop_lists)]
                count("items", before - len(c.kids))
            elif c.ltype == b"CLRS" and plan.old_clrs:
                before = len(c.kids)
                c.kids = [k for k in c.kids if k.cid in _CLRS_KEEP]
                count("colour", before - len(c.kids))
            elif c.ltype == b"PRin" and plan.advanced_3d:
                prin = _first(c.kids, b"prin")
                if prin is not None and _ADVANCED_3D in prin.body[:52]:
                    prin.body = _CLASSIC_3D_PRIN
                    for k in c.kids:
                        if k.cid == b"prda":
                            k.body = _CLASSIC_3D_PRDA
                    count("renderer")
            elif c.ltype == b"FEE " and fee_drop:
                before = len(c.kids)
                c.kids = [k for k in c.kids if k.cid not in fee_drop]
                count("items", before - len(c.kids))
            elif c.ltype == b"Layr" and plan.drop_item_ids:
                for k in c.kids:
                    if k.is_list(b"tdgp"):
                        kept, i = [], 0
                        while i < len(k.kids):
                            if (k.kids[i].cid == b"tdmn" and _match_name(k.kids[i]) == _SOURCE_OPTIONS
                                    and i + 1 < len(k.kids) and k.kids[i + 1].is_list()):
                                i += 2
                                count("source options")
                                continue
                            kept.append(k.kids[i])
                            i += 1
                        k.kids = kept
                        break
            fix(c.kids, c)

    fix(chunks)
    if relink:
        count("psd", _relink(chunks, relink, project_file))
    return _dump(chunks, trailer), changes


# --------------------------------------------------------------- check

def _safe(obj, attr: str):
    try:
        value = getattr(obj, attr)
    except Exception:  # noqa: BLE001
        return "?"
    if isinstance(value, float):
        return round(value, 6)
    return value if isinstance(value, (int, str, bool, type(None))) else repr(value)


def _signature(path: Path):
    """Susunan project yang harus sama sebelum dan sesudah diturunkan."""
    import py_aep

    project = py_aep.parse(str(path)).project
    items = []
    for iid in sorted(project.items):
        it = project.items[iid]
        items.append((iid, _safe(it, "type_name"), _safe(it, "name")))
    comps = []
    for comp in project.compositions:
        layers = []
        for layer in comp.layers:
            try:
                effects = tuple(_safe(e, "match_name") for e in layer.effects.properties)
            except Exception:  # noqa: BLE001
                effects = ()
            parent = getattr(layer, "parent", None)
            layers.append((_safe(layer, "index"), _safe(layer, "name"), _safe(layer, "in_point"),
                           _safe(layer, "out_point"), _safe(layer, "start_time"), _safe(layer, "enabled"),
                           _safe(parent, "index") if parent is not None else None, effects))
        comps.append((comp.id, _safe(comp, "name"), _safe(comp, "width"), _safe(comp, "height"),
                      _safe(comp, "frame_rate"), _safe(comp, "duration"), tuple(layers)))
    return items, comps


def _has_replaced_layers(chunks: Sequence[_Chunk], plan: Optional[_Plan] = None) -> bool:
    """Ada layer model 3D / parametric mesh (yang akan jadi shape layer)?"""
    models = _model_items(chunks)
    for _comp, _number, layer in _comp_layers(chunks):
        ld = _first(layer.kids, b"ldta")
        if ld is not None and _newer_layer(ld.body, models, plan) in ("model", "mesh"):
            return True
    return False


def _display_names(path: Path) -> Dict[Tuple[int, int], str]:
    """Nama layer seperti yang tampil di AE (juga yang mengikuti nama source-nya)."""
    try:
        import py_aep
        project = py_aep.parse(str(path)).project
        return {(comp.id, number): layer.name
                for comp in project.compositions for number, layer in enumerate(comp.layers, 1)}
    except Exception:  # noqa: BLE001 - tanpa nama pun hasilnya tetap bisa dibuka
        return {}


def compare(original: Path, converted: Path) -> Tuple[int, int, List[str]]:
    """(comp, layer, perbedaan) antara project asli dan hasil turunannya."""
    try:
        a_items, a_comps = _signature(original)
    except Exception as exc:  # noqa: BLE001 - project asli tidak terbaca py_aep: tidak bisa dibandingkan
        return 0, 0, [_("Project asli tidak bisa dibaca untuk dibandingkan: %s") % exc]
    try:
        b_items, b_comps = _signature(converted)
    except Exception as exc:  # noqa: BLE001
        return 0, 0, [_("Hasil tidak bisa dibaca: %s") % exc]
    problems: List[str] = []
    if a_items != b_items:
        problems.append(_("Daftar item berbeda (%d -> %d item).") % (len(a_items), len(b_items)))
    b_by_id = {c[0]: c for c in b_comps}
    for comp in a_comps:
        other = b_by_id.get(comp[0])
        if other is None:
            problems.append(_("Comp hilang: %s") % comp[1])
        elif other != comp:
            problems.append(_("Comp berbeda: %s") % comp[1])
        if len(problems) >= 10:
            break
    layers = sum(len(c[6]) for c in a_comps)
    return len(a_comps), layers, problems


# --------------------------------------------------------------- main entry

def downgrade(src: Path, dst: Optional[Path] = None, progress: Optional[ProgressFn] = None,
              year: int = DEFAULT_YEAR) -> Downgraded:
    """Tulis salinan `src` yang bisa dibuka After Effects `year` (2019-2025). `src` tidak diubah."""
    tgt = target(year)
    src = Path(src)
    dst = Path(dst) if dst is not None else src.with_name(default_name(src, tgt.year))
    if dst.resolve() == src.resolve():
        raise DowngradeError(_("Simpan dengan nama lain: file asli tidak boleh ditimpa."))
    if progress:
        progress(_("Membaca %s ...") % src.name)
    data = src.read_bytes()
    fmt, sub, major, minor = _head_info(data)
    version = "%d.%d" % (major, minor)
    if fmt > NEWEST_FORMAT:
        raise DowngradeError(_("Project ini dari After Effects %s, lebih baru dari yang didukung (sampai 2026).")
                             % version)
    if fmt < tgt.fmt or (fmt == tgt.fmt and sub <= tgt.sub) or major <= tgt.major:
        raise DowngradeError(_("Project ini (After Effects %s) sudah bisa dibuka di After Effects %d.")
                             % (version, tgt.year))
    plan = _Plan(tgt.major)
    chunks = _load(data)[0]
    ignored = _ignored(chunks, plan)
    names = _display_names(src) if _has_replaced_layers(chunks, plan) else None
    relink: Dict[str, str] = {}
    copies: List[Tuple[str, Path]] = []
    missing: List[str] = []
    unchecked: List[str] = []
    if plan.psd_copy:
        psds = psd_footage(chunks)
        if psds:
            relink, copies, missing, unchecked = _copy_psds(psds, psd_folder(dst), progress, tgt.year)
    if progress:
        progress(_("Menurunkan ke After Effects %d...") % tgt.year)
    out, changes = convert(data, names, tgt.year, relink=relink, project_file=str(dst.resolve()))
    tmp = dst.with_name(dst.name + ".tmp")
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_bytes(out)
    os.replace(tmp, dst)
    if progress:
        progress(_("Memeriksa susunan comp dan layer..."))
    comps, layers, mismatches = compare(src, dst)
    return Downgraded(src, dst, version, comps, layers, changes, ignored, mismatches, tgt.year,
                      copies, missing, unchecked)


def summary_lines(res: Downgraded) -> List[str]:
    """Ringkasan hasil (dipakai command line, laporan collect dan jendela aplikasi)."""
    lines = []
    if res.ok:
        lines.append(_("Susunan sama dengan aslinya: %d comp, %d layer.") % (res.comps, res.layers))
    else:
        lines.append(_("PERHATIAN: susunan hasil berbeda dari aslinya:"))
        lines.extend("  " + m for m in res.mismatches)
    if res.ignored:
        lines.append(_("Diabaikan di After Effects %d:") % res.year)
        lines.extend("  - " + n for n in res.ignored)
    lines.extend(psd_lines(res))
    return lines


def psd_lines(res: Downgraded) -> List[str]:
    """Catatan salinan PSD untuk After Effects 2019."""
    lines = []
    if res.psd_copies:
        lines.append(_("PSD dari Photoshop versi baru berisi info compositor yang tidak terbaca After Effects %d. "
                       "%d file disalin tanpa info itu (layer dan gambarnya sama) ke folder %s, dan project ini "
                       "memakai salinan tersebut.") % (res.year, len(res.psd_copies), psd_folder(res.dst).name))
    if res.psd_missing:
        lines.append(_("PSD tidak ditemukan, jadi tidak bisa disalin untuk After Effects %d (%d): %s. PSD yang "
                       "disimpan Photoshop versi baru tidak bisa dibuka After Effects %d.")
                     % (res.year, len(res.psd_missing), _names(res.psd_missing), res.year))
    if res.psd_unchecked:
        lines.append(_("PSD tidak bisa diperiksa (%d): %s") % (len(res.psd_unchecked), _names(res.psd_unchecked)))
    return lines


def _names(paths: Sequence[str]) -> str:
    return _examples([p.replace("\\", "/").rsplit("/", 1)[-1] for p in paths])
