import base64
from pathlib import Path
from io import BytesIO

import cairosvg
from PIL import Image

from models.badge_details import BadgeDetails
from xml.sax.saxutils import escape


class CircleRenderer:

    WIDTH = 512
    HEIGHT = 512

    # The actual physical size the badge renders at (in px, if opened
    # directly, or points if placed in a document). This is completely
    # separate from WIDTH/HEIGHT above — those just define the internal
    # coordinate system all the layout math below is written in.
    # Set to 380 to match the real badge's actual size (kept square —
    # width and height must stay equal or the circle gets stretched
    # into an oval).
    DISPLAY_SIZE = 380

    CENTER_X = 256
    CENTER_Y = 256

    OUTER_RADIUS = 220
    WHITE_RING_RADIUS = 191
    INNER_RADIUS = 158

    # Curved text (program category / date) sits centered INSIDE the
    # WHITE ring band — between INNER_RADIUS and WHITE_RING_RADIUS.
    ARC_TEXT_RADIUS = (INNER_RADIUS + WHITE_RING_RADIUS) // 2 - 1

    # Ribbon vertical placement: top edge at ~43% of INNER_RADIUS below
    # center, bottom edge at ~91% of INNER_RADIUS below center (close
    # to, but not touching, the inner circle's own border).
    RIBBON_TOP = CENTER_Y + round(INNER_RADIUS * 0.426)
    RIBBON_BOTTOM = CENTER_Y + round(INNER_RADIUS * 0.913)

    # --- Everything below here is NEW: previously the logo box and
    # the achievement-text/partner-logo slot used fixed pixel values
    # (x="181" y="175" width="150" height="34", text y="248"...) that
    # didn't move when INNER_RADIUS changed — which is exactly why
    # bumping INNER_RADIUS from 155 to 163 threw the spacing off
    # (logo too narrow for the space, "Winner" sitting too close under
    # it, a big gap left over before the ribbon). Deriving these from
    # INNER_RADIUS the same way RIBBON_TOP/BOTTOM already are fixes
    # that permanently — any future radius change keeps everything in
    # proportion automatically. Ratios below are measured off the
    # reference badge template.
    LOGO_Y_TOP = CENTER_Y - round(INNER_RADIUS * 0.496)
    LOGO_HEIGHT = round(INNER_RADIUS * 0.252)
    LOGO_HALF_WIDTH = round(INNER_RADIUS * 0.574)
    LOGO_X = CENTER_X - LOGO_HALF_WIDTH
    LOGO_WIDTH = LOGO_HALF_WIDTH * 2

    # "Achievement" wordmark / partner-logo slot: centered roughly
    # halfway between the logo and the ribbon.
    ACHIEVEMENT_Y = CENTER_Y + round(INNER_RADIUS * 0.1)
    SECONDARY_SLOT_HEIGHT = round(INNER_RADIUS * 0.25)
    SECONDARY_SLOT_HALF_WIDTH = round(INNER_RADIUS * 0.68)

    # Where logo assets live, relative to this file — change if yours
    # live somewhere else.
    # logo_path = Path(__file__).resolve().parent / "assets" / "microsoft_logo.png"
    logo_path = r"C:\Users\Admin\Downloads\badge-generator (15) 1\badge-generator\services\badge\assets\microsoft_logo.png"


    def _embed_logo(self, logo_path: str) -> str:
        if not logo_path:
            return ""
        path = Path(logo_path)
        data = path.read_bytes()
        encoded = base64.b64encode(data).decode("ascii")
        return f"data:image/png;base64,{encoded}"

    def render_badge(self, badge: BadgeDetails) -> str:

        # --- Center logo (e.g. Microsoft) ---
        logo_uri = self._embed_logo(
            str(self.logo_path)
        )
        logo_image = f"""
        <image
            href="{logo_uri}"
            xlink:href="{logo_uri}"
            x="{self.LOGO_X}"
            y="{self.LOGO_Y_TOP}"
            width="{self.LOGO_WIDTH}"
            height="{self.LOGO_HEIGHT}"
            preserveAspectRatio="xMidYMid meet"/>
        """

        # --- "Achievement" wordmark OR partner logo, between the center
        # logo and the ribbon banner ---
        if badge.partner_logo_path:
            partner_uri = self._embed_logo(
                badge.partner_logo_path
            )
            slot_y = self.ACHIEVEMENT_Y - self.SECONDARY_SLOT_HEIGHT // 2
            secondary_element = f"""
        <image
            href="{partner_uri}"
            xlink:href="{partner_uri}"
            x="{self.CENTER_X - self.SECONDARY_SLOT_HALF_WIDTH}"
            y="{slot_y}"
            width="{self.SECONDARY_SLOT_HALF_WIDTH * 2}"
            height="{self.SECONDARY_SLOT_HEIGHT}"
            preserveAspectRatio="xMidYMid meet"/>
        """
        else:
            secondary_element = f"""
        <text
            x="{self.CENTER_X}"
            y="{self.ACHIEVEMENT_Y}"
            text-anchor="middle"
            dominant-baseline="middle"
            font-family="'Segoe UI', Arial, sans-serif"
            font-size="34"
            font-weight="600"
            fill="{badge.inner_colour}">
            {badge.achievement_name}
        </text>
        """

        arc_left = self.CENTER_X - self.ARC_TEXT_RADIUS
        arc_right = self.CENTER_X + self.ARC_TEXT_RADIUS

        bottom_arc_radius = self.ARC_TEXT_RADIUS + 6
        bottom_left = self.CENTER_X - bottom_arc_radius
        bottom_right = self.CENTER_X + bottom_arc_radius

        svg = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     xmlns:xlink="http://www.w3.org/1999/xlink"
     width="{self.DISPLAY_SIZE}"
     height="{self.DISPLAY_SIZE}"
     viewBox="0 0 512 512">

    <defs>
        <!-- Top Arc: radius centered in the WHITE ring band -->
        <path
            id="topArc"
            d="M {arc_left} {self.CENTER_Y} A {self.ARC_TEXT_RADIUS} {self.ARC_TEXT_RADIUS} 0 0 1 {arc_right} {self.CENTER_Y}"/>

        <!-- Bottom Arc: same radius, reversed sweep so text reads upright -->
        <path
            id="bottomArc"
            d="M {bottom_left} {self.CENTER_Y} A {bottom_arc_radius} {bottom_arc_radius} 0 0 0 {bottom_right} {self.CENTER_Y}"/>

        <!-- Clips the ribbon to the white-ring/outer-ring border -->
        <clipPath id="ribbonClip">
            <circle cx="{self.CENTER_X}" cy="{self.CENTER_Y}" r="{self.WHITE_RING_RADIUS}"/>
        </clipPath>
    </defs>

    <!-- Outer coloured ring -->
    <circle
        cx="{self.CENTER_X}"
        cy="{self.CENTER_Y}"
        r="{self.OUTER_RADIUS}"
        fill="{badge.inner_colour}"/>

    <!-- White ring with black border -->
    <circle
        cx="{self.CENTER_X}"
        cy="{self.CENTER_Y}"
        r="{self.WHITE_RING_RADIUS}"
        fill="white"
        stroke="black"
        stroke-width="3"/>

    <!-- Inner circle -->
    <circle
        cx="{self.CENTER_X}"
        cy="{self.CENTER_Y}"
        r="{self.INNER_RADIUS}"
        fill="white"
        stroke="black"
        stroke-width="3"/>

    <!-- Activity Track Name (Curved Top Text, sits inside the white ring) -->
    <text
        font-family="'Segoe UI', Arial, sans-serif"
        font-size="18"
        font-weight="700"
        letter-spacing="0.4"
        fill="black">
        <textPath href="#topArc"
                  xlink:href="#topArc"
                  startOffset="49.89%"
                  text-anchor="middle">
            {badge.activity_track_name}
        </textPath>
    </text>

    <!-- Center Logo -->
    {logo_image}

    <!-- "Achievement" wordmark OR partner logo -->
    {secondary_element}

    <!-- Horizontal Ribbon Banner, clipped to the white-ring border -->
    <rect
        x="0"
        y="{self.RIBBON_TOP}"
        width="{self.WIDTH}"
        height="{self.RIBBON_BOTTOM - self.RIBBON_TOP}"
        fill="{badge.outer_colour}"
        clip-path="url(#ribbonClip)"/>

    <!-- Text inside Ribbon (Program / Achievement category) -->
    <text
        x="256"
        y="{(self.RIBBON_TOP + self.RIBBON_BOTTOM) // 2}"
        text-anchor="middle"
        dominant-baseline="middle"
        font-family="'Segoe UI', Arial, sans-serif"
        font-size="24"
        font-weight="600"
        fill="white">
        {badge.program_category}
    </text>

    <!-- Date on Bottom Arc (Upright, sits inside the white ring) -->
    <text
        font-size="16"
        font-weight="700"
        font-family="'Segoe UI', Arial, sans-serif"
        fill="black">
        <textPath href="#bottomArc"
                  xlink:href="#bottomArc"
                  startOffset="50%"
                  text-anchor="middle"
                  dy="-3">
            {badge.date}
        </textPath>
    </text>

</svg>
"""
        # return svg
        png_bytes = cairosvg.svg2png(
        bytestring=svg.encode("utf-8"),
        output_width=self.DISPLAY_SIZE,
        output_height=self.DISPLAY_SIZE,
        )

        image = Image.open(
            BytesIO(png_bytes)
        ).convert("RGBA")

        return image