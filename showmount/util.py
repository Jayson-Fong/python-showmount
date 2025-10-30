import random
import socket
import struct
from typing import Tuple


def random_uint() -> int:
    """Generate a random 32-bit unsigned integer."""
    return random.randint(0, 0xFFFFFFFF)


def recv_query_results(sock: socket.socket, buffer_size: int = 4096):
    if sock.type == socket.SOCK_DGRAM:
        data, addr = sock.recvfrom(buffer_size)
        return data

    marker_bytes = sock.recv(4)
    if len(marker_bytes) < 4:
        raise ConnectionError("Incomplete record marker")

    (marker,) = struct.unpack(">I", marker_bytes)
    last_fragment = bool(marker & 0x80000000)
    length = marker & 0x7FFFFFFF

    if not last_fragment:
        raise NotImplementedError("Multi-fragment RPC not implemented")

    data = bytearray()
    while len(data) < length:
        chunk = sock.recv(length - len(data))
        if not chunk:
            raise ConnectionError("Connection closed before full message received")
        data.extend(chunk)

    return bytes(data)


def encode_uint(value: int) -> bytes:
    return struct.pack(">I", value & 0xFFFFFFFF)


def decode_uint(data: bytes, offset: int) -> Tuple[int, int]:
    (value,) = struct.unpack_from(">I", data, offset)
    return value, offset + 4


def encode_string(value: str) -> bytes:
    raw = value.encode("utf-8")
    length = len(raw)
    pad = (4 - (length % 4)) % 4
    return struct.pack(">I", length) + raw + (b"\x00" * pad)


def decode_string(data: bytes, offset: int) -> Tuple[str, int]:
    (length,) = struct.unpack_from(">I", data, offset)
    offset += 4
    raw = data[offset : offset + length]
    offset += length + ((4 - length % 4) % 4)
    return raw.decode("utf-8", "replace"), offset
