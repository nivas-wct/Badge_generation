from pathlib import Path

from models.badge_details import BadgeDetails
from services.badge.renderers.circle_renderer import CircleRenderer


def main():

    badge = BadgeDetails()

    badge.program_category = "Winner"
    badge.achievement_name = "Top Performer"
    badge.activity_track_name = "SureStep Skilling"
    badge.date = "2026"

    badge.logo_name = "Microsoft"

    # Set the actual path to your downloaded Microsoft logo
    badge.logo_path = "services/badge/assets/microsoft_logo.png"

    badge.partner_logo = None
    badge.partner_logo_path = None

    badge.outer_colour = "#18BFCA"
    badge.inner_colour = "#005E6A"

    renderer = CircleRenderer()

    svg = renderer.render_badge(badge)

    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / "circle_badge.svg"

    output_file.write_text(
        svg,
        encoding="utf-8",
    )

    print(f"Generated: {output_file}")


if __name__ == "__main__":
    main()