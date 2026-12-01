#!/usr/bin/env python3
"""
Remove the first page from every PDF in a folder.

Your originals are never changed. The trimmed copies are saved, with the same
file names, in a new subfolder called "First page removed".

Setup (once):   py -m pip install pypdf
Run:            py remove_first_page.py "C:\\path\\to\\folder"
                or just  py remove_first_page.py  and pick the folder in a window.
"""
import sys
from pathlib import Path

try:
    from pypdf import PdfReader, PdfWriter
except ImportError:
    sys.exit("Missing dependency. Run:  py -m pip install pypdf")

OUTPUT_FOLDER = "First page removed"


def choose_folder():
    """Ask for a folder: a folder-picker window if possible, otherwise type it in."""
    try:
        import tkinter
        from tkinter import filedialog
        root = tkinter.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        folder = filedialog.askdirectory(title="Choose the folder of PDFs")
        root.destroy()
        return folder
    except Exception:
        return input("Paste the path of the folder of PDFs: ").strip().strip('"')


def remove_first_page(src, dst):
    """Write src to dst without its first page. Returns the new page count."""
    reader = PdfReader(src)
    if reader.is_encrypted:
        reader.decrypt("")  # opens PDFs that are locked against editing but have no password
    pages = len(reader.pages)
    if pages < 2:
        raise ValueError("only has 1 page, so nothing would be left")
    writer = PdfWriter()
    writer.append(reader, pages=(1, pages))  # keeps links and bookmarks for the kept pages
    if reader.metadata:
        writer.add_metadata({k: v for k, v in reader.metadata.items() if isinstance(v, str)})
    with open(dst, "wb") as f:
        writer.write(f)
    return pages - 1


def main():
    interactive = len(sys.argv) < 2
    folder = Path(sys.argv[1] if not interactive else choose_folder() or "")
    if not str(folder) or not folder.is_dir():
        sys.exit(f"Not a folder: {folder}")

    pdfs = sorted(p for p in folder.iterdir() if p.is_file() and p.suffix.lower() == ".pdf")
    if not pdfs:
        sys.exit(f"No PDFs found in {folder}")

    out_dir = folder / OUTPUT_FOLDER
    out_dir.mkdir(exist_ok=True)
    print(f"Removing the first page from {len(pdfs)} PDF(s) in {folder}\n")

    done = failed = 0
    for pdf in pdfs:
        try:
            left = remove_first_page(pdf, out_dir / pdf.name)
            print(f"  OK       {pdf.name}  ({left} page{'s' if left != 1 else ''} left)")
            done += 1
        except Exception as e:
            print(f"  SKIPPED  {pdf.name}: {e}")
            failed += 1

    print(f"\nDone: {done} saved to \"{out_dir}\"" + (f", {failed} skipped" if failed else ""))
    if interactive:
        input("\nPress Enter to close...")


if __name__ == "__main__":
    main()
