import re

from pdf_parser import PDFParser
from utils.text_cleaner import TextCleaner


class BadgeTextService:

    def __init__(self):

        self.parser = PDFParser()

    def extract_values(
            self,
            pdf_path
    ):

        # -----------------------------------------
        # Complete PDF Text
        # -----------------------------------------

        full_text = (
            self.parser.extract_complete_pdf_text(
                pdf_path
            )
        )

        text = full_text

        # -----------------------------------------
        # Extract only required section.
        # -----------------------------------------

        text = self.extract_required_section(
            text
        )

        # -----------------------------------------
        # Clean unwanted text.
        # -----------------------------------------

        text = TextCleaner.clean(
            text
        )

        # -----------------------------------------
        # Return extracted values.
        # -----------------------------------------

        return {

            "program_category":
                self.get_program_category(
                    text
                ),

            "achievement_name":
                self.get_achievement_name(
                    text
                ),

            "activity_track_name":
                self.get_activity_name(
                    text
                ),

            "date":
                self.get_date(
                    text
                ),

            "logo_name":
                self.get_logo_name(
                    full_text
                ),

            "partner_logo":
                self.get_partner_logo(
                    text
                ),

            "colour":
                self.get_colour(
                    text
                )

        }

    def extract_required_section(
            self,
            text
    ):

        # -----------------------------------------
        # Step 1:
        # Go to LAST Badge Template Creation Form.
        # -----------------------------------------

        start = text.rfind(
            "Badge Template Creation Form"
        )

        if start == -1:
            return text

        text = text[
            start + len(
                "Badge Template Creation Form"
            ):
        ]

        # -----------------------------------------
        # Step 2:
        # Stop at ISSUED BY.
        # -----------------------------------------

        end = text.find(
            "ISSUED BY"
        )

        if end != -1:

            text = text[:end]

        # -----------------------------------------
        # Step 3:
        # Take LAST occurrence of Choose.
        # -----------------------------------------

        choose_index = text.rfind(
            "Choose"
        )

        if choose_index == -1:
            return text

        text = text[choose_index:]

        return text

    def get_program_category(
            self,
            text
    ):

        pattern = (
            r"Program or achievement category\s*(.*?)\s*Achievement Name"
        )

        return self.get_value(
            text,
            pattern
        )

    def get_achievement_name(
            self,
            text
    ):

        # Activity Track Name documents.

        pattern = (
            r"Achievement Name\s*(.*?)\s*Activity Track Name"
        )

        value = self.get_value(
            text,
            pattern
        )

        if value:

            value = value.replace(
                "<Microsoft Logo>",
                ""
            ).strip()

            return value

        # Activity Name documents.

        pattern = (
            r"Achievement Name\s*(.*?)\s*Activity Name"
        )

        value = self.get_value(
            text,
            pattern
        )

        if value:

            value = value.replace(
                "<Microsoft Logo>",
                ""
            ).strip()

            return value

        return None

    def get_activity_name(
            self,
            text
    ):

        # Case-1

        pattern = (
            r"Activity Track Name\s*(.*?)\s*Partner Logo"
        )

        value = self.get_value(
            text,
            pattern
        )

        if value:

            return value

        # Case-2

        pattern = (
            r"Activity Track Name\s*(.*?)\s*Date"
        )

        value = self.get_value(
            text,
            pattern
        )

        if value:

            return value

        # Case-3

        pattern = (
            r"Activity Name\s*(.*?)\s*Date"
        )

        return self.get_value(
            text,
            pattern
        )

    def get_date(
        self,
        text
    ):

        # Case-1
        pattern = (
            r"Date\s*(.*?)\s*Colour"
        )

        value = self.get_value(
            text,
            pattern
        )

        if value:

            return self._clean_date(value)


        # Case-2
        pattern = (
            r"Date\s*(.*?)\s*Color"
        )

        value = self.get_value(
            text,
            pattern
        )

        if value:

            return self._clean_date(value)


       # Case-3
        pattern = (
            r"Date\s*(.*)"
        )

        value = self.get_value(
            text,
            pattern
        )

        if value:
            return self._clean_date(value)

        return None

    def get_value(
            self,
            text,
            pattern
    ):

        match = re.search(
            pattern,
            text,
            re.DOTALL
        )

        if match:

            return match.group(
                1
            ).strip()

        return None

    def get_logo_name(
            self,
            text
    ):

        pattern = (
            r"ISSUED BY\s+([^\n\r]+)"
        )

        match = re.search(
            pattern,
            text
        )

        if match:

            issued_by_text = (
                match.group(1).strip()
            )

            # Example:
            # Microsoft Global Channel Partner Sales
            # ->
            # Microsoft

            return (
                issued_by_text.split()[0]
            )

        return None

    def get_partner_logo(
        self,
        text
    ):

        # Case-1
        pattern = (
            r"Partner Logo\s*(.*?)\s*Date"
        )

        value = self.get_value(
            text,
            pattern
        )

        if value:

            return value

        return None
        
    def get_colour(
            self,
            text
    ):

        # British spelling.

        pattern = (
            r"Colour\s*(.*?)\s*(?:Badge Template|ISSUED BY|$)"
        )

        value = self.get_value(
            text,
            pattern
        )

        if value:

            value = value.strip()

            if value != "":

                return value

        # American spelling.

        pattern = (
            r"Color\s*(.*?)\s*(?:Badge Template|ISSUED BY|$)"
        )

        value = self.get_value(
            text,
            pattern
        )

        if value:

            value = value.strip()

            if value != "":

                return value

        return None

    def _clean_date(
    self,
    value
    ):

        value = re.sub(
            r"Month\s+YYYY",
            "",
            value,
            flags=re.IGNORECASE
        )

        value = re.sub(
            r"Calendar\s+Year",
            "",
            value,
            flags=re.IGNORECASE
        )

        value = re.sub(
            r"\s+",
            " ",
            value
        ).strip()

        # -----------------------------------------
        # Convert FY XX -> 20XX
        # Examples:
        # FY 26  -> 2026
        # FY26   -> 2026
        # fy-27  -> 2027
        # -----------------------------------------
        match = re.fullmatch(
            r"FY[\s\-]*(\d{2})",
            value,
            flags=re.IGNORECASE,
        )

        if match:
            year = int(match.group(1))
            return f"20{year:02d}"

        return value