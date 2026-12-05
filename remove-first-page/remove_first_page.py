#!/usr/bin/env python3
"""
Remove the first page from every PDF in a folder, including PDFs inside its
subfolders (any depth).

Your originals are never changed. The trimmed copies go in a new folder next to
the one you pick, with the same subfolders and file names. For example, picking
  Downloads\\papers
saves the copies to
  Downloads\\papers (first page removed)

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

OLD_OUTPUT_FOLDER = "First page removed"  # made by the earlier version; never re-processed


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

    folder = folder.resolve()
    out_dir = folder.parent / f"{folder.name} (first page removed)"
    pdfs = sorted(
        p for p in folder.rglob("*")
        if p.is_file() and p.suffix.lower() == ".pdf"
        and OLD_OUTPUT_FOLDER not in p.relative_to(folder).parts
    )
    if not pdfs:
        sys.exit(f"No PDFs found in {folder} or its subfolders")

    print(f"Removing the first page from {len(pdfs)} PDF(s) in {folder}")
    print(f"Saving copies to {out_dir}\n")

    done = failed = 0
    width = len(str(len(pdfs)))
    for i, pdf in enumerate(pdfs, 1):
        rel = pdf.relative_to(folder)
        dst = out_dir / rel
        try:
            dst.parent.mkdir(parents=True, exist_ok=True)
            left = remove_first_page(pdf, dst)
            print(f"  [{i:>{width}}/{len(pdfs)}] OK       {rel}  ({left} page{'s' if left != 1 else ''} left)")
            done += 1
        except Exception as e:
            print(f"  [{i:>{width}}/{len(pdfs)}] SKIPPED  {rel}: {e}")
            failed += 1

    print(f"\nDone: {done} saved to \"{out_dir}\"" + (f", {failed} skipped" if failed else ""))
    if interactive:
        input("\nPress Enter to close...")


if __name__ == "__main__":
    main()
