from abc import ABC, abstractmethod
from PIL import Image, ImageDraw, ImageFont


class BaseRenderer(ABC):

    def __init__(self):

        self.width = 600
        self.height = 600

        self.microsoft_font = ImageFont.truetype(
            "seguisb.ttf",      # Segoe UI Semibold
            30
        )

        self.program_font = ImageFont.truetype(
            "seguisb.ttf",
            35,
        )

        self.activity_font = ImageFont.truetype(
            "seguisb.ttf",
            52
        )

        self.main_title_font = ImageFont.truetype(
            "seguisb.ttf",
            74
        )

        self.date_font = ImageFont.truetype(
            "seguisb.ttf",
            30
        )

    def create_canvas(self):

        return Image.new(
            "RGBA",
            (self.width, self.height),
            "white",
        )

    def draw_centered_text(
        self,
        image,
        text,
        y,
        font,
        fill="black",
    ):

        if not text:
            return

        draw = ImageDraw.Draw(image)

        bbox = draw.textbbox(
            (0, 0),
            text,
            font=font,
        )

        image_width = image.width

        text_width = bbox[2] - bbox[0]

        x = (image_width - text_width) // 2

        draw.text(
            (x, y),
            text,
            fill=fill,
            font=font,
        )

    def draw_centered_spaced_text(
    self,
    image,
    text,
    y,
    font,
    fill="white",
    spacing=3,
    ):
        draw = ImageDraw.Draw(image)

        widths = []
        total_width = 0

        for ch in text:
            bbox = draw.textbbox((0, 0), ch, font=font)
            w = bbox[2] - bbox[0]
            widths.append(w)
            total_width += w

        total_width += spacing * (len(text) - 1)

        x = (image.width - total_width) / 2

        for ch, w in zip(text, widths):
            # Fake bold
            draw.text((x, y), ch, font=font, fill=fill)
            draw.text((x + 1, y), ch, font=font, fill=fill)

            x += w + spacing

    def save(
        self,
        image,
        output_path,
    ):

        image.save(output_path)

    @abstractmethod
    def render_badge(
        self,
        badge,
    ):
        """
        Every renderer must implement this.
        """
        pass