"""Turunkan project After Effects 2020-2026 ke format After Effects 2019 (16.0), tanpa After Effects.

After Effects hanya bisa menyimpan mundur dua versi (File > Save As > Save a Copy As), dan versi
lamanya sudah tidak bisa diunduh lagi. Modul ini menyusun ulang isi file .aep (RIFX) secara langsung:

- penanda versi (chunk `head` dan `svap`) disamakan dengan file asli dari AE 2019 (16.0.0 build 235);
- data setiap layer (`ldta`) dipotong dari 164 ke 160 byte: sejak AE 2023 ada id layer track matte
  di akhirnya, dan AE 2019 menolak data yang lebih panjang ("chunk in file too big");
- bagian yang belum ditulis AE 2019 dibuang: `mrid`, colour management project (`pcms`, `PwCs`,
  `pdvc` dan teksnya), id item (`iide`, `idpc`), `comr`, layer tampilan bawaan comp (`DLay`),
  `ppSn`, grup Source Options di setiap layer, dan colour management footage di `CLRS`.

Susunan item, comp, layer, efek, keyframe dan teks tidak diubah. Fitur yang belum ada di AE 2019
diabaikan:

- grup yang tidak dikenal (mis. Taper / Wave di stroke shape) tetap ada di file, AE 2019 melewatinya;
- track matte dari layer yang bukan tepat di atasnya (AE 2023) dilepas: AE 2019 selalu memakai
  layer di atasnya sebagai matte, jadi hasilnya akan salah kalau dibiarkan;
- renderer Advanced 3D (AE 2024) diganti Classic 3D;
- layer jenis baru yang membuat AE 2019 berhenti: environment light jadi ambient light, layer model 3D
  dan parametric mesh jadi shape layer kosong (tetap di urutan, nama, waktu dan parent-nya).

Semua itu dicatat di `Downgraded.ignored`. Setelah ditulis, hasilnya dibaca ulang dengan py_aep dan
dibandingkan dengan aslinya (item, comp, layer, efek). Diuji dengan membukanya di After Effects 2019.
"""

from __future__ import annotations

import os
import struct
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Set, Tuple

from .i18n import _

ProgressFn = Callable[[str], None]

#: byte 1 / byte 3 chunk `head` dan kata versi (byte 4-7, juga `svap`) dari file asli AE 2019
FORMAT_2019 = 93
SUBVERSION_2019 = 4
WORD_2019 = bytes.fromhex("0b0006eb")             # 16.0.0 build 235
NEWEST_FORMAT = 97                                 # After Effects 2026

_OPAQUE_LISTS = {b"btdk"}                          # LIST yang isinya teks, bukan chunk
_TOP_DROP = {b"mrid"}
_TOP_DROP_WITH_TEXT = {b"pcms", b"PwCs", b"pdvc"}  # tiap chunk ini diikuti satu Utf8
_ITEM_DROP = {b"iide", b"idpc", b"comr"}
_ITEM_DROP_LISTS = {b"DLay"}
_FEE_DROP = {b"ppSn"}
_CLRS_KEEP = {b"epid", b"apid", b"linl", b"embp", b"ipws", b"dcui", b"prgb"}   # isi CLRS di AE 2019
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
#: perbaikan untuk jenis layer yang belum ada di AE 2019 (bisa dimatikan untuk pengujian)
FIXES = {"environment light": True, "mesh": True, "model": True}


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
    ignored: List[str] = field(default_factory=list)    # fitur yang diabaikan AE 2019
    mismatches: List[str] = field(default_factory=list)  # beda susunan setelah dibaca ulang (harus kosong)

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
            return h[1], h[3], "%d.%d" % (major, minor)
        pos += 8 + size + (size & 1)
    raise DowngradeError(_("Versi project tidak terbaca."))


def default_name(src: Path) -> str:
    return Path(src).stem + "_AE2019.aep"


# --------------------------------------------------------------- what AE 2019 ignores

def _ignored(chunks: Sequence[_Chunk]) -> List[str]:
    """Fitur di project ini yang belum ada di AE 2019 (dibaca sebelum dikonversi)."""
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
            if _loose_matte(ld.body, prev_id):
                mattes.append(label)
            kind = _newer_layer(ld.body, models)
            if kind:
                newer[kind].append(label)
            prev_id = lid
        renderer = next((k for k in item.kids if k.is_list(b"PRin")), None)   # milik comp ini saja
        prin = _first(renderer.kids, b"prin") if renderer is not None else None
        if prin is not None and _ADVANCED_3D in prin.body[:52]:
            calder.append(name)
        visit(item.kids)

    visit(chunks)
    notes = []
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


def _newer_layer(ldta: bytes, models: Set[int]) -> str:
    """Jenis layer yang baru ada setelah AE 2019 ("" kalau bukan)."""
    if len(ldta) < 140:
        return ""
    layer_type, sub = ldta[_LAYER_TYPE], ldta[_LIGHT_MESH]
    if layer_type == _MODEL_LAYER or (layer_type == 0 and struct.unpack(">I", ldta[40:44])[0] in models):
        return "model"
    if layer_type == _MESH_LAYER:
        return "mesh"
    if layer_type == _LIGHT_LAYER and sub == _ENVIRONMENT:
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

def convert(data: bytes, names: Optional[Dict[Tuple[int, int], str]] = None) -> Tuple[bytes, Dict[str, int]]:
    """Isi .aep (AE 2020-2026) -> isi .aep dengan susunan AE 2019. Mengembalikan (bytes, ringkasan).

    `names`: nama tampil layer {(id comp, nomor layer): nama} untuk layer model 3D / mesh yang tidak
    punya nama sendiri (mengikuti footage-nya atau nama bawaan): setelah jadi shape layer, nama itu
    ditulis ke layer-nya supaya tetap sama."""
    chunks, trailer = _load(data)
    changes: Dict[str, int] = {}
    models = _model_items(chunks)

    def count(key: str, n: int = 1) -> None:
        if n:
            changes[key] = changes.get(key, 0) + n

    for c in chunks:
        if c.cid == b"head" and len(c.body) >= 8:
            b = bytearray(c.body)
            b[1], b[3], b[4:8] = FORMAT_2019, SUBVERSION_2019, WORD_2019
            c.body = bytes(b)
        elif c.cid == b"svap" and len(c.body) >= 4:
            c.body = WORD_2019 + c.body[4:]
        elif c.cid == b"nnhd" and len(c.body) >= 28 and c.body[26:28] == b"\xfd\xe9":
            c.body = c.body[:26] + struct.pack(">H", 1252) + c.body[28:]   # AE 2026 Windows: UTF-8 -> 1252

    top, skip_text = [], False
    for c in chunks:
        if skip_text and c.cid == b"Utf8":
            skip_text = False
            continue
        skip_text = False
        if c.cid in _TOP_DROP:
            count("top")
            continue
        if c.cid in _TOP_DROP_WITH_TEXT:
            count("top")
            skip_text = True
            continue
        top.append(c)
    chunks[:] = top

    def release_mattes(item: _Chunk) -> None:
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
        kind = _newer_layer(ld.body, models)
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

    def fix(seq: List[_Chunk]) -> None:
        for c in seq:
            if c.cid == b"ldta" and len(c.body) == 164:              # semua record layer, juga viewer layer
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
                          if k.cid not in _ITEM_DROP and not (k.is_list() and k.ltype in _ITEM_DROP_LISTS)]
                count("items", before - len(c.kids))
            elif c.ltype == b"CLRS":
                before = len(c.kids)
                c.kids = [k for k in c.kids if k.cid in _CLRS_KEEP]
                count("colour", before - len(c.kids))
            elif c.ltype == b"PRin":
                prin = _first(c.kids, b"prin")
                if prin is not None and _ADVANCED_3D in prin.body[:52]:
                    prin.body = _CLASSIC_3D_PRIN
                    for k in c.kids:
                        if k.cid == b"prda":
                            k.body = _CLASSIC_3D_PRDA
                    count("renderer")
            elif c.ltype == b"FEE ":
                before = len(c.kids)
                c.kids = [k for k in c.kids if k.cid not in _FEE_DROP]
                count("items", before - len(c.kids))
            elif c.ltype == b"Layr":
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
            fix(c.kids)

    fix(chunks)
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


def _has_replaced_layers(chunks: Sequence[_Chunk]) -> bool:
    """Ada layer model 3D / parametric mesh (yang akan jadi shape layer)?"""
    models = _model_items(chunks)
    for _comp, _number, layer in _comp_layers(chunks):
        ld = _first(layer.kids, b"ldta")
        if ld is not None and _newer_layer(ld.body, models) in ("model", "mesh"):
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

def downgrade(src: Path, dst: Optional[Path] = None, progress: Optional[ProgressFn] = None) -> Downgraded:
    """Tulis salinan `src` yang bisa dibuka After Effects 2019. `src` tidak diubah."""
    src = Path(src)
    dst = Path(dst) if dst is not None else src.with_name(default_name(src))
    if dst.resolve() == src.resolve():
        raise DowngradeError(_("Simpan dengan nama lain: file asli tidak boleh ditimpa."))
    if progress:
        progress(_("Membaca %s ...") % src.name)
    data = src.read_bytes()
    fmt, sub, version = read_version(data)
    if fmt > NEWEST_FORMAT:
        raise DowngradeError(_("Project ini dari After Effects %s, lebih baru dari yang didukung (sampai 2026).")
                             % version)
    if fmt < FORMAT_2019 or (fmt == FORMAT_2019 and sub <= SUBVERSION_2019):
        raise DowngradeError(_("Project ini (After Effects %s) sudah bisa dibuka di After Effects 2019.") % version)
    chunks = _load(data)[0]
    ignored = _ignored(chunks)
    names = _display_names(src) if _has_replaced_layers(chunks) else None
    if progress:
        progress(_("Menurunkan ke After Effects 2019..."))
    out, changes = convert(data, names)
    tmp = dst.with_name(dst.name + ".tmp")
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_bytes(out)
    os.replace(tmp, dst)
    if progress:
        progress(_("Memeriksa susunan comp dan layer..."))
    comps, layers, mismatches = compare(src, dst)
    return Downgraded(src, dst, version, comps, layers, changes, ignored, mismatches)


def summary_lines(res: Downgraded) -> List[str]:
    """Ringkasan hasil (dipakai command line, laporan collect dan jendela aplikasi)."""
    lines = []
    if res.ok:
        lines.append(_("Susunan sama dengan aslinya: %d comp, %d layer.") % (res.comps, res.layers))
    else:
        lines.append(_("PERHATIAN: susunan hasil berbeda dari aslinya:"))
        lines.extend("  " + m for m in res.mismatches)
    if res.ignored:
        lines.append(_("Diabaikan di After Effects 2019:"))
        lines.extend("  - " + n for n in res.ignored)
    return lines
