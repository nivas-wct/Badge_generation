import os
import tempfile

import streamlit as st

from models.badge_details import BadgeDetails
from services.badge_text_service import BadgeTextService
from services.badge_image_service import BadgeImageService
from services.highlighted_text_service import HighlightedTextService
from services.validation_service import ValidationService
from services.badge.badge_generation_service import (
    BadgeGenerationService,
)


st.set_page_config(
    page_title="Badge Generator",
    page_icon="🏅",
    layout="wide",
)

st.title("🏅 Badge Generator")
st.write("Upload a badge PDF to extract its details and generate the badge.")


# ---------------------------------------------------
# PDF UPLOAD
# ---------------------------------------------------

uploaded_file = st.file_uploader(
    "Upload Badge PDF",
    type=["pdf"],
)


generate_button = st.button(
    "Generate Badge",
    type="primary",
    disabled=uploaded_file is None,
)


# ---------------------------------------------------
# GENERATION
# ---------------------------------------------------

if generate_button:

    # -----------------------------------------------
    # Save uploaded PDF temporarily
    # -----------------------------------------------

    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".pdf",
    ) as temp_file:

        temp_file.write(
            uploaded_file.getbuffer()
        )

        pdf_path = temp_file.name

    try:

        with st.spinner("Processing badge..."):

            # ---------------------------------------
            # SERVICES
            # ---------------------------------------

            text_service = BadgeTextService()
            image_service = BadgeImageService()
            highlighted_service = HighlightedTextService()
            validation_service = ValidationService()
            generator = BadgeGenerationService()

            # ---------------------------------------
            # Extract text
            # ---------------------------------------

            values = text_service.extract_values(
                pdf_path
            )

            # ---------------------------------------
            # Extract badge image
            # ---------------------------------------

            badge_image = image_service.extract_badge_image(
                pdf_path
            )

            # ---------------------------------------
            # OCR
            # ---------------------------------------

            ocr_values = highlighted_service.extract_values(
                pdf_path
            )

            shape = ocr_values.get("shape")
            outer_colour = ocr_values.get("outer_colour")
            inner_colour = ocr_values.get("inner_colour")

            if values["partner_logo"] is None:

                values["partner_logo"] = (
                    ocr_values.get("partner_logo")
                )

            # ---------------------------------------
            # Validation
            # ---------------------------------------

            validation_service.validate(
                values,
                shape,
                outer_colour,
                inner_colour,
                badge_image,
            )

            # ---------------------------------------
            # Badge Details
            # ---------------------------------------

            badge_details = BadgeDetails()

            badge_details.program_category = (
                values["program_category"]
            )

            badge_details.achievement_name = (
                values["achievement_name"]
            )

            badge_details.activity_track_name = (
                values["activity_track_name"]
            )

            badge_details.date = values["date"]

            badge_details.logo_name = (
                values["logo_name"]
            )

            badge_details.partner_logo = (
                values["partner_logo"]
            )

            badge_details.badge_image = badge_image
            badge_details.badge_shape = shape
            badge_details.outer_colour = outer_colour
            badge_details.inner_colour = inner_colour

            # ---------------------------------------
            # Generate Badge
            # ---------------------------------------

            generated_badge = generator.generate_badge(
                badge=badge_details,
            )

        # -------------------------------------------
        # SUCCESS
        # -------------------------------------------

        st.success("Badge generated successfully!")

        # -------------------------------------------
        # Show extracted information
        # -------------------------------------------

        st.subheader("Extracted Details")

        col1, col2 = st.columns(2)

        with col1:
            st.write(
                "**Program Category:**",
                values["program_category"],
            )

            st.write(
                "**Achievement Name:**",
                values["achievement_name"],
            )

            st.write(
                "**Activity Track Name:**",
                values["activity_track_name"],
            )

            st.write(
                "**Date:**",
                values["date"],
            )

            st.write(
                "**Logo Name:**",
                values["logo_name"],
            )

        with col2:
            st.write(
                "**Partner Logo:**",
                values["partner_logo"],
            )

            st.write(
                "**Badge Shape:**",
                shape,
            )

            st.write(
                "**Outer Colour:**",
                outer_colour,
            )

            st.write(
                "**Inner Colour:**",
                inner_colour,
            )

        # -------------------------------------------
        # Images
        # -------------------------------------------

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Extracted Badge")

            if badge_image and os.path.exists(
                badge_image
            ):

                st.image(
                    badge_image,
                    use_container_width=True,
                )

        with col2:

            st.subheader("Generated Badge")

            st.image(
                generated_badge,
                use_container_width=True,
            )

            # ---------------------------------------
            # Download
            # ---------------------------------------

            with open(
                generated_badge,
                "rb",
            ) as file:

                st.download_button(
                    label="Download Generated Badge",
                    data=file,
                    file_name="badge_generated.png",
                    mime="image/png",
                    use_container_width=True,
                )

    except ValueError as e:

        st.error(str(e))

    except Exception as e:

        st.exception(e)

    finally:

        # -------------------------------------------
        # Delete temporary PDF
        # -------------------------------------------

        if os.path.exists(pdf_path):
            os.remove(pdf_path)