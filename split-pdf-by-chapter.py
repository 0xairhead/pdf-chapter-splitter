#!/usr/bin/env python3
import fitz  # PyMuPDF
import re
import os
import argparse
import sys

def slugify(text):
    """Converts text to a slugified filename (lowercase, hyphens)."""
    text = text.lower()
    text = re.sub(r'[_\s]+', '-', text)
    text = re.sub(r'[^a-z0-9-]', '', text)
    return text.strip('-')

def get_toc_from_outlines(doc):
    toc = doc.get_toc(simple=True)
    chapters = []
    if not toc:
        return []

    print(f"Found {len(toc)} bookmark entries.")
    for level, title, page_num in toc:
        if level == 1:
             chapters.append((page_num, title))
    return chapters

def scan_for_chapter_headers(doc):
    print("No bookmarks found. Scanning text for 'Chapter X' headers...")
    
    found_chapters = []
    seen_pages = set()
    
    # "Chapter <number>" - we want to be careful not to include the long description that follows
    # immediately on the next line if it's too long.
    chapter_pattern = re.compile(r'^\s*Chapter\s+(\d+)', re.IGNORECASE)
    appendix_pattern = re.compile(r'^\s*Appendix\s+([A-Z])', re.IGNORECASE)
    special_sections = ["Index of Terms", "Bibliography", "Preface"] 

    for i in range(len(doc)):
        try:
            page = doc.load_page(i)
            text = page.get_text("text")
            lines = [l.strip() for l in text.split('\n') if l.strip()]
            
            if not lines:
                continue

            for line_idx, line in enumerate(lines[:3]):
                
                # A. Check for "Chapter X"
                match = chapter_pattern.match(line)
                if match:
                    if i + 1 not in seen_pages:
                        # Just use the Chapter X line as the title base, maybe look for ONE short line after
                        title = line
                        if line_idx + 1 < len(lines):
                            next_line = lines[line_idx+1]
                            # Heuristic: Only append if it looks like a title (short-ish)
                            # The previous run showed it grabbing huge paragraphs.
                            # Let's limit to < 100 chars for the "Title" part
                            if len(next_line) < 100:
                                title += f" {next_line}"
                        
                        found_chapters.append((i + 1, title))
                        seen_pages.add(i + 1)
                        break

                # B. Check for "Appendix X"
                match_app = appendix_pattern.match(line)
                if match_app:
                    if i + 1 not in seen_pages:
                        found_chapters.append((i + 1, line))
                        seen_pages.add(i + 1)
                        break
                
                # C. Special Sections
                for section in special_sections:
                    if line.lower().startswith(section.lower()):
                         if i + 1 not in seen_pages:
                             found_chapters.append((i + 1, section))
                             seen_pages.add(i + 1)
                             break
                if i + 1 in seen_pages: break

        except Exception as e:
            print(f"Error scanning page {i}: {e}")

    sorted_chapters = sorted(found_chapters, key=lambda x: x[0])
    
    if sorted_chapters and sorted_chapters[0][0] > 1:
        sorted_chapters.insert(0, (1, "Front Matter"))
        
    return sorted_chapters

def split_pdf(pdf_path, output_dir=None):
    if not os.path.isfile(pdf_path):
        print(f"Error: File '{pdf_path}' not found.")
        sys.exit(1)

    if output_dir is None:
        base_name = os.path.splitext(os.path.basename(pdf_path))[0]
        output_dir = f"{base_name}_chapters"

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Created output directory: {output_dir}")

    try:
        doc = fitz.open(pdf_path)
        print(f"Opened '{pdf_path}' ({len(doc)} pages).")

        chapters = get_toc_from_outlines(doc)

        if not chapters:
            chapters = scan_for_chapter_headers(doc)
        
        if not chapters:
            print("Could not detect any chapters or bookmarks. Splitting aborted.")
            return

        print(f"\nIdentified {len(chapters)} sections. Splitting...")

        for i, (start_page, title) in enumerate(chapters):
            start_idx = start_page - 1
            
            if i < len(chapters) - 1:
                end_page = chapters[i+1][0]
                end_idx = end_page - 1
            else:
                end_idx = len(doc) - 1 
            
            if end_idx < start_idx:
                continue
            
            # Clean up title for slug
            # 1. Remove "Chapter X" prefix
            clean_title = re.sub(r'chapter\s+\d+[:\s]*', '', title, flags=re.IGNORECASE)
            clean_title = re.sub(r'appendix\s+[a-z]+[:\s]*', '', clean_title, flags=re.IGNORECASE)
            
            slug = slugify(clean_title)
            
            # If slug became empty (e.g. just "Chapter 1"), fallback to "chapter-1"
            if not slug:
                slug = slugify(title)

            output_filename = f"{i:02d}-{slug}.pdf"
            output_path = os.path.join(output_dir, output_filename)
            
            new_doc = fitz.open()
            new_doc.insert_pdf(doc, from_page=start_idx, to_page=end_idx)
            new_doc.save(output_path)
            new_doc.close()
            
            print(f"  [Pages {start_page}-{end_idx+1}] -> {output_filename}")

        print(f"\nSuccessfully split into {len(chapters)} files in '{output_dir}/'.")

    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        if 'doc' in locals():
            doc.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Split a PDF into chapters.")
    parser.add_argument("pdf_file", help="Path to the PDF file to split.")
    parser.add_argument("-o", "--output", help="Output directory (optional).")
    
    args = parser.parse_args()
    
    split_pdf(args.pdf_file, args.output)
