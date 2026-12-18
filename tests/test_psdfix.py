"""Salinan PSD tanpa info compositor (blok cinf) untuk After Effects 2019."""

import struct
from pathlib import Path

import pytest

from collect_files_plus import psdfix


def _block(key: bytes, data: bytes, pad: int) -> bytes:
    """Blok info tambahan seperti yang ditulis Photoshop: panjang asli, lalu nol sampai kelipatan `pad`."""
    return b"8BIM" + key + struct.pack(">I", len(data)) + data + b"\0" * ((-len(data)) % pad)


def make_psd(path: Path, blocks=(), pad: int = 4, version: int = 1, size=(4, 4)) -> Path:
    """PSD kecil tanpa layer: 3 channel 8 bit, satu image resource, blok-blok `blocks` di ujung bagian layer."""
    w, h = size
    header = b"8BPS" + struct.pack(">H", version) + b"\0" * 6 + struct.pack(">HIIHH", 3, h, w, 8, 3)
    res = b"8BIM" + struct.pack(">H", 0x03ED) + b"\0\0" + struct.pack(">I", 16) + bytes(range(16))
    tail = b"".join(_block(k, d, pad) for k, d in blocks)
    layer_mask = struct.pack(">I", 0) + struct.pack(">I", 0) + tail     # layer info kosong, global mask kosong
    image = struct.pack(">H", 0) + bytes((i * 7) % 256 for i in range(3 * w * h))
    data = (header + struct.pack(">I", 0) + struct.pack(">I", len(res)) + res
            + struct.pack(">I", len(layer_mask)) + layer_mask + image)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


CINF = b"\0\0\0\x10" + b"compositor info!" + b"x"        # 21 byte: panjang ganjil seperti di Photoshop 2026
CAI = bytes(range(77))
BLOCKS = [(b"Patt", b""), (b"CAI ", CAI), (b"cinf", CINF), (b"OCIO", b"ocio" * 2)]


def _keys(path: Path):
    with open(path, "rb") as f:
        tail = psdfix._layout(f)[3]
    return [key for key, _a, _b in psdfix._blocks(tail)]


@pytest.mark.parametrize("pad", [4, 2])
def test_copy_without_cinf(tmp_path, pad):
    src = make_psd(tmp_path / "a.psd", BLOCKS, pad=pad)
    before = src.read_bytes()
    assert psdfix.unreadable_blocks(src) == ["cinf"]
    assert psdfix.readable_copy_needed(src) is True

    dst = tmp_path / "out" / "a.psd"
    removed = psdfix.write_readable_copy(src, dst)
    assert src.read_bytes() == before                                   # asli tidak diubah
    assert removed == len(_block(b"cinf", CINF, pad))
    assert psdfix.unreadable_blocks(dst) == [] and psdfix.readable_copy_needed(dst) is False
    assert _keys(dst) == [b"Patt", b"CAI ", b"OCIO"]                     # blok lain tetap, urutannya sama
    out = dst.read_bytes()
    assert len(out) == len(before) - removed
    assert out[:26] == before[:26]                                      # header sama
    image = 2 + 3 * 16
    assert out[-image:] == before[-image:]                              # gambar sama persis
    assert before.replace(_block(b"cinf", CINF, pad), b"")[:40] == out[:40]
    assert not list(tmp_path.joinpath("out").glob("*.tmp"))


def test_no_cinf_means_no_copy(tmp_path):
    src = make_psd(tmp_path / "b.psd", [(b"Patt", b""), (b"CAI ", CAI)])
    assert psdfix.unreadable_blocks(src) == [] and psdfix.readable_copy_needed(src) is False
    dst = tmp_path / "c.psd"
    assert psdfix.write_readable_copy(src, dst) == 0
    assert dst.read_bytes() == src.read_bytes()
    plain = make_psd(tmp_path / "d.psd")                                # tanpa blok sama sekali
    assert psdfix.readable_copy_needed(plain) is False


def test_files_that_cannot_be_checked(tmp_path):
    assert psdfix.readable_copy_needed(tmp_path / "tidak-ada.psd") is None
    (tmp_path / "x.psd").write_bytes(b"bukan psd")
    assert psdfix.readable_copy_needed(tmp_path / "x.psd") is None
    psb = make_psd(tmp_path / "big.psb", BLOCKS, version=2)
    assert psdfix.readable_copy_needed(psb) is None
    with pytest.raises(psdfix.PsdError):
        psdfix.unreadable_blocks(psb)
    cut = make_psd(tmp_path / "cut.psd", BLOCKS)
    cut.write_bytes(cut.read_bytes()[:60])
    assert psdfix.readable_copy_needed(cut) is None
