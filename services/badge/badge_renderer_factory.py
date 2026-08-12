from services.badge.renderers.circle_renderer import CircleRenderer
from services.badge.renderers.diamond_renderer import DiamondRenderer


class BadgeRendererFactory:

    @staticmethod
    def get_renderer(
        badge_shape: str,
    ):

        if not badge_shape:
            raise ValueError(
                "Badge shape is required."
            )

        badge_shape = badge_shape.lower()

        if badge_shape == "circle":
            return CircleRenderer()

        if badge_shape == "diamond":
            return DiamondRenderer()

        raise ValueError(
            f"Unsupported badge shape: {badge_shape}"
        )