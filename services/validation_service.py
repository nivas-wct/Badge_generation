from datetime import datetime
import re

class ValidationService:

    FIELD_RULES = {
        "program_category": {
            "display": "Program Category",
            "required": True,
            "max_length": 35
        },
        "achievement_name": {
            "display": "Achievement Name",
            "required": True,
            "max_length": 15
        },
        "activity_track_name": {
            "display": "Activity Track Name",
            "required": True,
            "max_length": 35
        },
        "date": {
            "display": "Date",
            "required": True
        },
        "logo_name": {
            "display": "Logo Name",
            "required": True
        },
        "partner_logo": {
            "display": "Partner Logo",
            "required": False
        }
    }

    def validate(
    self,
    values,
    shape,
    outer_colour,
    inner_colour,
    badge_image
    ):

        self._validate_fields(values)

        self._validate_shape(shape, badge_image)

        self._validate_colour(
            outer_colour,
            inner_colour,
            badge_image
        )

        self._validate_date(
            values.get("date")
        )

        print("\nValidation Successful\n")

        return True

    def _validate_fields(
        self,
        values
    ):

        for field, rule in self.FIELD_RULES.items():

            value = values.get(field)

            if (
                rule["required"]
                and (
                    value is None
                    or str(value).strip() == ""
                )
            ):

                raise ValueError(
                    f"{rule['display']} is required."
                )

            if not value:
                continue

            value = str(value).strip()

            # Skip length validation when Achievement Name is a logo
            if field == "achievement_name":

                if (
                    "logo" in value.lower()
                    or "<" in value
                    or ">" in value
                ):
                    continue

            if (
                "max_length" in rule
                and len(value) > rule["max_length"]
            ):

                raise ValueError(
                    f"{rule['display']} exceeds "
                    f"{rule['max_length']} characters."
                )

    def _validate_shape(
    self,
    shape,
    badge_image
    ):
        # Shape detected from OCR
        if shape:
            return

        # Badge image exists, so generation can still use it
        if badge_image:
            return

        raise ValueError(
            "Unable to determine the badge shape. "
            "Please highlight the badge in the document or provide a badge image."
        )

    def _validate_colour(
    self,
    outer_colour,
    inner_colour,
    badge_image
    ):

        # If badge image exists, generation service can infer colours.
        if badge_image:
            return

        if (
            outer_colour is None
            or str(outer_colour).strip() == ""
        ):
            raise ValueError(
                "Unable to determine the badge colours. "
                "Please highlight the badge or provide a badge image."
            )

        if (
            inner_colour is None
            or str(inner_colour).strip() == ""
        ):
            raise ValueError(
                "Unable to determine the badge colours. "
                "Please highlight the badge or provide a badge image."
            )

    def _validate_date(self, date):

        if date is None or str(date).strip() == "":
            raise ValueError("Date is required.")

        date = str(date).strip()

        # YYYY
        if re.fullmatch(r"\d{4}", date):
            return

        # Month YYYY
        try:
            datetime.strptime(date, "%B %Y")
            return
        except ValueError:
            pass

        # FY 26 / FY26
        if re.fullmatch(r"FY\s?\d{2}", date, flags=re.IGNORECASE):
            return

        raise ValueError(
            "Date must be either "
            "'Month YYYY' (Example: June 2026), "
            "'YYYY' (Example: 2026), "
            "or 'FY 26'."
        )