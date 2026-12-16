"""Compare opaque native player OAM pixels against the emulator framebuffer."""

from PIL import Image


def visible_pixels(path, syms, read):
    """Count player sprite's opaque pixels visible in the actual framebuffer."""
    frame = Image.open(path).convert("RGB")
    assert frame.size == (240, 160)
    sprite = syms["gSprites"] + read(syms["gPlayerAvatar"] + 4, 1) * 68
    tile, palette = read(sprite + 4, 2) & 1023, read(sprite + 4, 2) >> 12
    found = []
    for i in range(128):
        address = 0x07000000 + i * 8
        v0, v1, v2 = read(address, 2), read(address + 2, 2), read(address + 4, 2)
        if v2 & 1023 == tile and v2 >> 12 == palette and not v0 & 0x300:
            found.append((v0, v1))
    assert len(found) == 1, ("player OAM", found)
    v0, v1 = found[0]
    assert not v0 & 0x2C00
    dims = [
        [(8, 8), (16, 16), (32, 32), (64, 64)],
        [(16, 8), (32, 8), (32, 16), (64, 32)],
        [(8, 16), (8, 32), (16, 32), (32, 64)],
    ]
    width, height = dims[v0 >> 14][v1 >> 14]
    x0, y0 = v1 & 511, v0 & 255
    x0 = x0 - 512 if x0 >= 256 else x0
    y0 = y0 - 256 if y0 >= 160 else y0
    assert 0 <= x0 <= 240 - width and 0 <= y0 <= 160 - height
    colors = []
    for i in range(16):
        v = read(0x05000200 + palette * 32 + i * 2, 2)
        colors.append(
            tuple(((v >> s) & 31) << 3 | ((v >> s) & 31) >> 2 for s in (0, 5, 10))
        )
    stride = width // 8 if read(0x04000000, 2) & 64 else 32
    expected = visible = 0
    for y in range(height):
        for x in range(width):
            X = width - 1 - x if v1 & 0x1000 else x
            Y = height - 1 - y if v1 & 0x2000 else y
            index = tile + (Y // 8) * stride + X // 8
            b = read(0x06010000 + index * 32 + (Y % 8) * 4 + (X % 8) // 2, 1)
            color = (b >> (4 * (X % 2))) & 15
            if color:
                expected += 1
                visible += frame.getpixel((x0 + x, y0 + y)) == colors[color]
    assert expected > 0
    return visible, expected
