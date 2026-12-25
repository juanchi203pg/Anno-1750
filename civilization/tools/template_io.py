"""Geometry-only readers and a Minecraft 1.21.1 structure NBT writer.

Supports vanilla structure NBT and Sponge schematic v2/v3. It never preserves
entities, inventories, commands, or block-entity NBT in generated templates.
"""
from __future__ import annotations

from dataclasses import dataclass
import gzip
import re
import struct
from pathlib import Path
from structure_audit import NBT

DATA_VERSION = 3955
MAX_VOLUME = 500_000
STATE_RE = re.compile(r"^(?P<id>[a-z0-9_.-]+:[a-z0-9_./-]+)(?:\[(?P<props>[^\[\]]+)\])?$")


@dataclass(frozen=True, order=True)
class State:
    id: str
    props: tuple[tuple[str, str], ...] = ()

    @classmethod
    def from_text(cls, text: str):
        match = STATE_RE.fullmatch(text)
        if not match:
            raise ValueError(f"invalid block state: {text}")
        pairs = []
        for prop in (match.group("props") or "").split(","):
            if prop:
                key, separator, value = prop.partition("=")
                if not separator or not re.fullmatch(r"[a-z0-9_]+", key) or not re.fullmatch(r"[a-z0-9_.-]+", value):
                    raise ValueError(f"invalid property: {prop}")
                pairs.append((key, value))
        if len(dict(pairs)) != len(pairs):
            raise ValueError(f"duplicate state property: {text}")
        return cls(match.group("id"), tuple(sorted(pairs)))

    @classmethod
    def from_nbt(cls, value):
        p = value.get("Properties", {})
        return cls.from_text(value["Name"] + ("[" + ",".join(f"{k}={v}" for k,v in p.items()) + "]" if p else ""))

    def text(self):
        return self.id + ("[" + ",".join(f"{k}={v}" for k, v in self.props) + "]" if self.props else "")


@dataclass
class Template:
    size: tuple[int, int, int]
    blocks: dict[tuple[int, int, int], State]
    block_entity_count: int = 0
    entity_count: int = 0
    data_version: int = DATA_VERSION

    def validate(self):
        if len(self.size) != 3 or any(type(n) is not int or n <= 0 or n > 1024 for n in self.size):
            raise ValueError(f"invalid dimensions: {self.size}")
        if self.size[0] * self.size[1] * self.size[2] > MAX_VOLUME:
            raise ValueError(f"volume exceeds {MAX_VOLUME} blocks")
        for pos, state in self.blocks.items():
            if len(pos) != 3 or any(type(x) is not int or not 0 <= x < n for x,n in zip(pos, self.size)):
                raise ValueError(f"out of bounds: {pos}")
            if State.from_text(state.text()) != state:
                raise ValueError("malformed state")
        return self


def decode_varints(raw: bytes, limit: int):
    result = []
    value = shift = 0
    for byte in raw:
        if shift == 28 and byte & 0xF8:
            raise ValueError("invalid palette VarInt")
        value |= (byte & 127) << shift
        if byte & 128:
            shift += 7
            if shift >= 35:
                raise ValueError("oversized palette VarInt")
        else:
            result.append(value)
            if len(result) > limit:
                raise ValueError("too many palette entries")
            value = shift = 0
    if shift or len(result) != limit:
        raise ValueError("truncated or incorrectly sized BlockData")
    return result


def read_template(path: Path, palette_index: int | None = None) -> Template:
    if path.stat().st_size > 64 * 1024 * 1024:
        raise ValueError('source file exceeds 64 MiB limit')
    root = NBT(path.read_bytes()).root()
    if path.suffix.lower() == ".schem":
        root = root.get("Schematic", root)
        version = root.get("Version")
        if version not in (2, 3):
            raise ValueError("only Sponge schematic v2 and v3 are supported")
        size = tuple(root[k] for k in ("Width", "Height", "Length"))
        base = Template(size, {}).validate()
        blocks = root["Blocks"] if version == 3 else root
        palette = {}
        for name, i in blocks["Palette"].items():
            if i in palette or not isinstance(i, int) or i < 0:
                raise ValueError("invalid palette index")
            palette[i] = State.from_text(name)
        count = size[0] * size[1] * size[2]
        raw = blocks["Data" if version == 3 else "BlockData"]
        if not isinstance(raw, bytes):
            raise ValueError("expected a byte array for BlockData")
        for i, state in enumerate(decode_varints(raw, count)):
            if state not in palette:
                raise ValueError("missing palette entry")
            x = i % size[0]
            z = (i // size[0]) % size[2]
            y = i // (size[0] * size[2])
            base.blocks[x,y,z] = palette[state]
        base.block_entity_count = len(blocks.get("BlockEntities", []))
        base.entity_count = len(root.get("Entities", []))
        base.data_version = root.get("DataVersion", -1)
        # Offset is intentionally discarded: output origin is minimum corner.
        return base.validate()
    if path.suffix.lower() != ".nbt":
        raise ValueError("expected .nbt or .schem")
    if "palettes" in root:
        if palette_index is None:
            raise ValueError("multiple palettes: select an explicit --palette-index")
        if not 0 <= palette_index < len(root["palettes"]):
            raise ValueError("palette index out of range")
        palette = root["palettes"][palette_index]
    else:
        if palette_index not in (None, 0):
            raise ValueError("single palette: only index zero is valid")
        palette = root["palette"]
    states = [State.from_nbt(p) for p in palette]
    base = Template(tuple(root["size"]), {}, data_version=root.get("DataVersion", -1)).validate()
    for b in root["blocks"]:
        pos = tuple(b["pos"])
        if pos in base.blocks or not 0 <= b["state"] < len(states):
            raise ValueError("duplicate position or invalid state index")
        base.blocks[pos] = states[b["state"]]
        base.block_entity_count += int("nbt" in b)
    base.entity_count = len(root.get("entities", []))
    return base.validate()


def field(kind: int, name: str, payload: bytes) -> bytes:
    raw = name.encode("ascii")
    return bytes([kind]) + struct.pack(">H", len(raw)) + raw + payload


def string(value: str) -> bytes:
    raw = value.encode("ascii")
    return struct.pack(">H", len(raw)) + raw


def int32(value: int) -> bytes:
    return struct.pack(">i", value)


def compound(parts) -> bytes:
    return b"".join(parts) + b"\x00"


def list_of(kind: int, payloads) -> bytes:
    data = list(payloads)
    return bytes([kind]) + int32(len(data)) + b"".join(data)


def template_bytes(template: Template, *, compress=True) -> bytes:
    template.validate()
    if template.block_entity_count or template.entity_count:
        raise ValueError("writer supports sanitized geometry only")
    palette = sorted(set(template.blocks.values()))
    lookup = {state: i for i, state in enumerate(palette)}
    def encode_state(state):
        p = [field(8, "Name", string(state.id))]
        if state.props:
            p.append(field(10, "Properties", compound(field(8,k,string(v)) for k,v in state.props)))
        return compound(p)
    def encode_block(pos, state):
        return compound([field(9,"pos",list_of(3,map(int32,pos))),field(3,"state",int32(lookup[state]))])
    raw = field(10, "", compound([
        field(3,"DataVersion",int32(DATA_VERSION)),
        field(9,"size",list_of(3,map(int32,template.size))),
        field(9,"palette",list_of(10,map(encode_state,palette))),
        field(9,"blocks",list_of(10,(encode_block(pos,state) for pos,state in sorted(template.blocks.items(),key=lambda v:(v[0][1],v[0][0],v[0][2]))))),
        field(9,"entities",list_of(10,[])),
    ]))
    return gzip.compress(raw, mtime=0) if compress else raw
