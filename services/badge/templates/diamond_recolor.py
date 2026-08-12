import colorsys
from pathlib import Path

from PIL import Image


def recolor_diamond_badge(image: Image.Image, outer_hex: str, inner_hex: str) -> Image.Image:
    """
    Recolors the diamond badge asset while preserving all of its original
    shading — gradients, the ribbon's fold highlight/shadow, antialiasing.

    Each pixel's *lightness variation relative to its zone's baseline* is
    preserved and re-centered on the target color's own lightness, rather
    than reusing the pixel's absolute original lightness. The hexagon
    fill in the source art is naturally very dark (median lightness
    ~16%), and at that lightness almost any hue reads as black — so
    reusing the raw original lightness silently overrode whatever inner
    color was requested, regardless of how bright it was. Re-centering on
    the target's own lightness fixes that: a bright inner_hex now
    actually looks bright, a dark one still looks dark, and the shading
    pattern (the gradient/bevel texture) still comes along either way
    since it's carried as a delta, not an absolute value.

    Classification is by lightness, not exact color matching (which is
    what made the old apply_theme() fragile):
      - near-white pixels (the border's white gap ring) are left alone
      - dark pixels (L < 30%) are the hexagon fill -> recolored toward inner_hex
      - everything else (the border + ribbon, which are already one
        colour family in the source art) -> recolored toward outer_hex

    outer_hex / inner_hex: single hex colors, e.g. "#26B8D2". If your
    badge.outer_colour/inner_colour are still "start-end" gradient
    strings from the old vector template, just pass the start color —
    the gradient look now comes from the source art's own shading, not
    from a second color, so the end color isn't needed here.
    """
    img = image.convert("RGBA")
    px = img.load()
    w, h = img.size

    def hex_to_rgb01(hex_color):
        hex_color = hex_color.lstrip("#")
        return tuple(int(hex_color[i:i+2], 16) / 255 for i in (0, 2, 4))

    # colorsys.rgb_to_hls returns (H, L, S) — in that order — not (H, S, L).
    outer_h, outer_target_l, outer_s = colorsys.rgb_to_hls(*hex_to_rgb01(outer_hex))
    inner_h, inner_target_l, inner_s = colorsys.rgb_to_hls(*hex_to_rgb01(inner_hex))

    # Measured medians from the source asset's two zones — the baseline
    # each pixel's lightness is treated as a delta away from.
    INNER_BASELINE_L = 0.165
    OUTER_BASELINE_L = 0.520

    # The delta is amplified before being re-applied. Without this, the
    # delta is mathematically preserved exactly but can become nearly
    # invisible against a very dark target color (e.g. going from L=0.08
    # to L=0.16 reads as much lower-contrast to the eye than the same
    # 0.08 span did against the source's original ~0.14-0.22 range) —
    # human contrast perception is roughly logarithmic, not linear, so
    # equal absolute deltas look weaker at low lightness. 1.8x keeps the
    # gradient clearly visible across the whole color range.
    CONTRAST_AMPLIFY = 1.8

    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue

            _, l_, _ = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)

            if l_ > 0.90:
                continue  # white gap ring — leave as-is

            if l_ < 0.30:
                target_h, target_s, target_l, baseline = inner_h, inner_s, inner_target_l, INNER_BASELINE_L
            else:
                target_h, target_s, target_l, baseline = outer_h, outer_s, outer_target_l, OUTER_BASELINE_L

            new_l = min(1.0, max(0.0, target_l + (l_ - baseline) * CONTRAST_AMPLIFY))

            nr, ng, nb = colorsys.hls_to_rgb(target_h, new_l, target_s)
            px[x, y] = (round(nr * 255), round(ng * 255), round(nb * 255), a)

    return img


def load_diamond_template(badge) -> Image.Image:
    """
    Drop-in replacement for DiamondRenderer.load_template(). Loads the
    base diamond artwork (exact colors baked in from the reference image)
    and recolors it to the badge's theme, returning a PIL Image directly
    — ready for draw_microsoft_header / draw_program_category / etc. to
    draw on top of, same as before.
    """
    base = Image.open(
        Path(__file__).parent.parent / "templates" / "diamond_template.png"
    )

    outer_hex = badge.outer_colour.split("-")[0].strip()
    inner_hex = badge.inner_colour.split("-")[0].strip()

    return recolor_diamond_badge(base, outer_hex, inner_hex)
