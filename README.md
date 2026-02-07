# PDF Chapter Splitter

A simple, universal Python tool to split PDF files into individual chapters.

It attempts to use the PDF's Table of Contents (Outline/Bookmarks) first. If bookmarks are not found, it falls back to scanning the document text for "Chapter X" headers and other common sections (Appendix, Index, etc.).

## Prerequisites

- Python 3.6+
- `pip`

## Installation

1.  **Clone the repository:**

    ```bash
    git clone https://github.com/yourusername/pdf-chapter-splitter.git
    cd pdf-chapter-splitter
    ```

2.  **Create a virtual environment (recommended):**

    ```bash
    python3 -m venv .venv
    source .venv/bin/activate  # In Windows: .venv\Scripts\activate
    ```

3.  **Install dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

## Usage

Simply run the script with the path to your PDF file:

```bash
python3 split-pdf-by-chapter.py "/path/to/your/file.pdf"
```

### Options

- `-o`, `--output`: Specify a custom output directory.

    ```bash
    python3 split-pdf-by-chapter.py "my_book.pdf" -o "my_output_folder"
    ```

## Features

- **Contents-Aware**: Uses PDF bookmarks (Table of Contents) if available.
- **Smart Fallback**: Scans text for "Chapter X", "Appendix X", "Index", etc., if bookmarks are missing.
- **Clean Filenames**: Automatically slugifies chapter titles (e.g., `01-introduction.pdf`) for easy sorting.
- **Universal**: Designed to work with most structured PDF documents.

## Dependencies

- [PyMuPDF](https://pymupdf.readthedocs.io/en/latest/) (aka `fitz`) - For fast PDF processing.

## License

MIT License. See `LICENSE` for details.
