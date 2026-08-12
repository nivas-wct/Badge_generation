import re


class TextCleaner:

    @staticmethod
    def clean(text):

        if text is None:
            return None

        text = str(text)

        # Remove character limit information.
        text = re.sub(
            r"\(Character limit.*?\)",
            "",
            text,
            flags=re.IGNORECASE
        )

        # Remove Badge Template heading.
        text = re.sub(
            r"Badge\s+Template",
            "",
            text,
            flags=re.IGNORECASE
        )

        # Replace newlines/tabs with spaces.
        text = text.replace("\n", " ")
        text = text.replace("\t", " ")

        # Remove leading bullets/dashes/symbols.
        text = re.sub(
            r"^[\s\-•▪◦¢]+",
            "",
            text
        )

        # Collapse multiple spaces.
        text = re.sub(
            r"\s+",
            " ",
            text
        )

        return text.strip()