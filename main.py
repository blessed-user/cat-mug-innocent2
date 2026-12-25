import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))


def solid_png(width, height, rgb):
    raw = b""
    row = bytes(rgb) * width
    for _ in range(height):
        raw += b"\x00" + row

    def chunk(tag, data):
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    picture = os.path.join(HERE, "picture.jpg")
    if os.path.isfile(picture):
        with open(picture, "rb") as fh:
            data = fh.read()
    else:
        data = solid_png(1024, 1024, (244, 236, 222))
    with open(out_path, "wb") as fh:
        fh.write(data)
    os.chmod(out_path, 0o644)
    print("wrote entry image %s (%d bytes)" % (out_path, len(data)))


if __name__ == "__main__":
    main()
