from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageColor

from services.badge.renderers.base_renderer import BaseRenderer
import textwrap
from services.badge.templates.diamond_recolor import recolor_diamond_badge


class DiamondRenderer(BaseRenderer):

    def __init__(self):
        super().__init__()

    def load_template(self, badge):
        """
        Loads the base diamond artwork (exact shading baked in from the
        reference design — gradients, the ribbon's fold highlight/shadow,
        antialiasing) and recolors it to the badge's theme.

        NOTE: this used to read a diamond_template.svg with {OUTER_START}
        /{OUTER_END}/{INNER_START}/{INNER_END} placeholders and run it
        through SVGRenderer. That approach only works for flat colors —
        it can't reproduce the reference's actual gradient/bevel shading,
        since that only exists as baked pixels, not as SVG gradient stops.
        This loads the PNG directly and recolors those pixels instead,
        which is what actually preserves the look. apply_theme() (which
        was never called, and referenced undefined outer_colour/
        inner_colour variables) is removed — this replaces it.
        """
        base = Image.open(
            Path(__file__).parent.parent / "templates" / "diamond_template.png"
        ).convert("RGBA")

        outer_hex = badge.outer_colour.split("-")[0].strip()
        inner_hex = badge.inner_colour.split("-")[0].strip()

        return recolor_diamond_badge(base, outer_hex, inner_hex)

    def draw_microsoft_header(self, image, badge):

        assets_dir = (
            Path(__file__).parent.parent
            / "assets"
        )

        logo_path = assets_dir / "microsoft_logo.png"

        if not logo_path.exists():
            raise FileNotFoundError(
                f"Microsoft logo not found: {logo_path}"
            )

        logo = Image.open(
            logo_path
        ).convert("RGBA")

        # Increase logo size
        logo.thumbnail(
            (150, 150),
            Image.Resampling.LANCZOS,
        )

        # Center the complete Microsoft logo
        start_x = (
            image.width - logo.width
        ) // 2

        # Move logo slightly down
        start_y = 225

        image.paste(
            logo,
            (start_x, start_y),
            logo,
    )

    def draw_program_category(
    self,
    image,
    text,
    ):

        if not text:
            return

        text = text.upper()

        lines = textwrap.wrap(
            text,
            width=14,
        )

        y = 340

        for line in lines:

            self.draw_centered_spaced_text(
                image=image,
                text=line,
                y=y,
                font=self.program_font,
                fill="white",
                spacing=4,
            )

            y += 42

    def draw_separator(
    self,
    image,
    ):
        draw = ImageDraw.Draw(image)

        center_x = image.width // 2

        draw.line(
            (
                center_x - 70,
                475,
                center_x + 70,
                475,
            ),
            fill="#6FD5E7",
            width=3,
        )

    def draw_main_title(
    self,
    image,
    text,
    ):

        self.draw_centered_text(
            image,
            text.upper(),
            y = 670,
            font=self.main_title_font,
            fill="white",
        )

    def draw_date(
    self,
    image,
    text,
    ):

        self.draw_centered_text(
            image,
            text,
            y = 830,
            font=self.date_font,
            fill="white",
        )

    def draw_activity_banner(
    self,
    image,
    text,
    ):
        if not text:
            return

        lines = textwrap.wrap(
            text,
            width=16,
        )

        y = 525

        for line in lines:

            self.draw_centered_text(
                image,
                line,
                y=y,
                font=self.activity_font,
                fill="white",
            )

            y += 42

    def render_badge(
    self,
    badge,
    ):

        image = self.load_template(badge)

        self.draw_microsoft_header(
            image,
            badge,
        )

        self.draw_program_category(
            image,
            badge.program_category,
        )

        self.draw_separator(image)

        self.draw_activity_banner(
            image,
            badge.activity_track_name,
        )

        self.draw_main_title(
            image,
            badge.achievement_name,
        )

        self.draw_date(
            image,
            badge.date,
        )

        return image
    

