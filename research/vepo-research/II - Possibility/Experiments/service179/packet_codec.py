"""Framing for local experiments on trusted data. No network decoder."""

from ctypes import CDLL, c_int, c_size_t, c_uint, c_ulonglong, c_void_p, create_string_buffer
from functools import cache
from struct import pack


@cache
def library():
    # Bind lazily so the purely combinatorial tools need no native library.
    lib = CDLL("/opt/homebrew/lib/libzstd.dylib")
    ptr, size = c_void_p, c_size_t

    def bind(name, result, *args):
        func = getattr(lib, "ZSTD_" + name)
        func.restype, func.argtypes = result, args

    bind("versionNumber", c_uint)
    if lib.ZSTD_versionNumber() != 10507:
        raise RuntimeError("expected Zstandard 1.5.7")
    bind("compressBound", size, size)
    bind("isError", c_uint, size)
    bind("getFrameContentSize", c_ulonglong, ptr, size)
    for kind in ("CCtx", "DCtx"):
        bind("create" + kind, ptr)
        bind("free" + kind, size, ptr)
    common = ptr, ptr, size, ptr, size, ptr, size
    bind("compress_usingDict", size, *common, c_int)
    bind("decompress_usingDict", size, *common)
    return lib


def transform(data, dictionary=b"", work=None):
    """Passing an operation budget selects compression, omitting it selects decode."""
    lib = library()
    if work is not None:
        work.charge("frames", 1, 3000)
        work.charge("input", len(data) + len(dictionary), 256 << 20)
        size = lib.ZSTD_compressBound(len(data))
        create, free = lib.ZSTD_createCCtx, lib.ZSTD_freeCCtx
        run, extra = lib.ZSTD_compress_usingDict, (9,)
    else:
        size = lib.ZSTD_getFrameContentSize(data, len(data))
        create, free = lib.ZSTD_createDCtx, lib.ZSTD_freeDCtx
        run, extra = lib.ZSTD_decompress_usingDict, ()
    if size > 32 << 20:
        raise OverflowError("unexpected frame size")
    out = create_string_buffer(size)
    ctx = create()
    if not ctx:
        raise MemoryError()
    try:
        n = run(ctx, out, size, data, len(data), dictionary, len(dictionary), *extra)
        if lib.ZSTD_isError(n) or (work is None and n != size):
            raise ValueError("Zstandard frame failure")
        return out.raw[:n]
    finally:
        free(ctx)


def frame(buf):
    return pack(">I", len(buf)) + buf


class Reader:
    def __init__(self, data):
        self.data = data
        self.i = 0

    def __bool__(self):
        return self.i < len(self.data)

    def read(self, n):
        self.i += n
        if self.i > len(self.data):
            raise ValueError("truncated packet")
        return self.data[self.i-n:self.i]

    def number(self, n):
        return int.from_bytes(self.read(n))

    def frame(self):
        return self.read(self.number(4))

    def rest(self, get):
        while self:
            yield get(self)


class Book:
    """Two-byte local ordinal with a literal escape."""
    def __init__(self, words):
        self.words = sorted(set(words))
        if len(self.words) >= 65535:
            raise OverflowError("local dictionary too large")
        self.ids = {s: pack(">H", i) for i, s in enumerate(self.words)}

    def encode(self, s):
        return self.ids[s] if s in self.ids else bytes([255, 255]) + frame(s)

    def get(self, reader):
        i = reader.number(2)
        return self.words[i] if i < 65535 else reader.frame()


EMPTY = ((), ())


class Codec:
    """Construct from just the donor tables and their paths."""

    def __init__(self, local, paths):
        self.local = local
        self.names = Book(z for table in local for z, _ in table)
        self.paths = Book(p.encode() for p in paths)

    def record(self, value):
        bag, edges = value
        return (frame(b"".join(map(frame, bag)))
                + frame(b"".join(map(self.names.encode, edges))))

    def dictionaries(self, keys):
        yield b""
        for table in self.local:
            yield b"".join(self.record(table.get(k, EMPTY)) for k in keys)

    def encode(self, start, changes, target, work):
        meta = bytearray()
        literals = []
        for key in changes:
            z, path = key
            value = target.get(key, EMPTY)
            if value == EMPTY:
                mode = 0
            elif value == self.local[1-start].get(key):
                mode = 1
            else:
                mode = 2
                literals.append(key)
            meta.extend(self.names.encode(z) + self.paths.encode(path.encode()) + bytes([mode]))
        msg = bytes([start]) + frame(transform(bytes(meta), work=work))
        if literals:
            raw = b"".join(self.record(target[k]) for k in literals)
            options = (bytes([i]) + transform(raw, d, work)
                       for i, d in enumerate(self.dictionaries(literals)))
            msg += frame(min(options, key=len))
        return frame(msg)

    def receive(self, response):
        """Every packet reads the original tables, even after earlier patches."""
        stream = Reader(response)
        start = stream.number(1)
        out = self.local[start].copy()
        while stream:
            packet = Reader(stream.frame())
            if packet.number(1) != start:
                raise ValueError("mixed packet baselines")
            ops = Reader(transform(packet.frame()))
            literals = []
            while ops:
                key = self.names.get(ops), self.paths.get(ops).decode()
                mode = ops.number(1)
                if mode == 0:
                    del out[key]
                elif mode == 1:
                    out[key] = self.local[1-start][key]
                elif mode == 2:
                    literals.append(key)
                else:
                    raise ValueError("unknown operation")
            if literals:
                body = packet.frame()
                dictionary = list(self.dictionaries(literals))[body[0]]
                raw = Reader(transform(body[1:], dictionary))
                for key in literals:
                    bag = tuple(Reader(raw.frame()).rest(Reader.frame))
                    edges = tuple(Reader(raw.frame()).rest(self.names.get))
                    out[key] = bag, edges
                if raw:
                    raise ValueError("extra literals")
            if packet:
                raise ValueError("extra packet data")
        return out
