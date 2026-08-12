# Badge_generation

A Python and Streamlit-powered application designed to extract details from badge PDFs, resolve company logos, and render/generate badges.

## Features

- **PDF Parsing & OCR**: Extract key text and badge details from PDF documents.
- **Logo Retrieval**: Automatic domain resolution and logo retrieval via Logo.dev.
- **Badge Rendering**: Generate custom badge images with circular rendering and highlights.
- **Interactive Streamlit Web App**: Upload badge PDFs, preview extracted details, and generate badges directly from the browser UI.

## Getting Started

### Prerequisites

- Python 3.10+
- Tesseract OCR (if using pytesseract for image-based PDFs)

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/nivas-wct/Badge_generation.git
   cd Badge_generation
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # On Windows (PowerShell):
   .venv\Scripts\Activate.ps1
   # On macOS/Linux:
   source .venv/bin/activate
   ```

3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure environment variables:
   - Copy `.env.example` to `.env`
   - Fill in your `LOGO_DEV_API_KEY` and other necessary credentials

### Usage

Run the Streamlit web application:
```bash
streamlit run app.py
```

Or run the CLI entry point:
```bash
python main.py
```
