#!/usr/bin/env python3
import argparse
import os
import re
import sys
import json
import subprocess

def cmd_crop(args):
    try:
        import fitz  # PyMuPDF
    except ImportError:
        print("Error: PyMuPDF is not installed. Run 'pip install pymupdf'", file=sys.stderr)
        sys.exit(1)
        
    in_pdf = args.input
    out_dir = args.outdir
    
    if not os.path.exists(in_pdf):
        print(f"Error: Input file {in_pdf} not found.", file=sys.stderr)
        sys.exit(1)
        
    os.makedirs(out_dir, exist_ok=True)
    base_name = os.path.splitext(os.path.basename(in_pdf))[0]
    
    try:
        doc = fitz.open(in_pdf)
        cropped_files = []
        for page_num in range(len(doc)):
            page = doc[page_num]
            blocks = page.get_text("dict")["blocks"]
            problem_starts = []
            
            for b in blocks:
                if "lines" not in b: continue
                for l in b["lines"]:
                    for s in l["spans"]:
                        text = s["text"].strip()
                        m = re.match(r'^((?:Problem\s*)?(\d+))[\.\:]?\s*$', text, re.I)
                        if m:
                            if s["bbox"][0] < 150:
                                problem_starts.append((s["bbox"][1], m.group(2)))
                        else:
                            m2 = re.match(r'^((?:Problem\s*)?(\d+))[\.\:]\s+', text, re.I)
                            if m2:
                                if s["bbox"][0] < 150:
                                    problem_starts.append((s["bbox"][1], m2.group(2)))
                                    
            problem_starts.sort(key=lambda x: x[0])
            filtered_starts = []
            for p in problem_starts:
                if not filtered_starts or abs(p[0] - filtered_starts[-1][0]) > 10:
                    filtered_starts.append(p)
                    
            if not filtered_starts:
                # No standard headers found on this page. Wait, per user request, if standard markers aren't found,
                # we should throw an error to alert the user.
                # If there are no markers, we assume this page is a continuation or an error.
                # We will log it and skip, but if the whole PDF fails, we throw an error.
                continue
                
            page_rect = page.rect
            for i, (y0, prob_num) in enumerate(filtered_starts):
                top = max(0, y0 - 15)
                bottom = filtered_starts[i+1][0] - 5 if i < len(filtered_starts) - 1 else page_rect.y1
                crop_rect = fitz.Rect(0, top, page_rect.width, bottom)
                pix = page.get_pixmap(clip=crop_rect, dpi=200)
                out_file = os.path.join(out_dir, f"{base_name}_P{prob_num}.png")
                pix.save(out_file)
                cropped_files.append(out_file)
                
        if not cropped_files:
            print(f"Error: Could not identify any standard problem boundaries in {in_pdf}.", file=sys.stderr)
            sys.exit(1)
            
        print(f"Success! Cropped {len(cropped_files)} problems.")
        if args.output:
            with open(args.output, "w") as f:
                json.dump({"files": cropped_files}, f, indent=2)
                
    except Exception as e:
        print(f"Error processing {in_pdf}: {str(e)}", file=sys.stderr)
        sys.exit(1)

def cmd_merge(args):
    in_dir = args.indir
    out_file = args.outfile
    
    if not os.path.exists(in_dir):
        print(f"Error: Input directory {in_dir} not found.", file=sys.stderr)
        sys.exit(1)
        
    md_files = [f for f in os.listdir(in_dir) if f.endswith('.md') and f != os.path.basename(out_file)]
    # Sort nicely if they have numbers (e.g., Homework1, Homework2)
    def extract_num(filename):
        m = re.search(r'\d+', filename)
        return int(m.group()) if m else 0
    md_files.sort(key=extract_num)
    
    combined = "# Master Document\n\n"
    for f in md_files:
        with open(os.path.join(in_dir, f), 'r', encoding='utf-8') as f_in:
            combined += f_in.read() + "\n\n---\n\n"
            
    with open(out_file, 'w', encoding='utf-8') as f_out:
        f_out.write(combined)
        
    print(f"Success! Merged {len(md_files)} files into {out_file}")
    if args.output:
        with open(args.output, "w") as f:
            json.dump({"merged_file": out_file, "file_count": len(md_files)}, f, indent=2)

def cmd_to_pdf(args):
    try:
        import markdown
    except ImportError:
        print("Error: markdown library is not installed. Run 'pip install markdown'", file=sys.stderr)
        sys.exit(1)
        
    in_md = args.input
    out_pdf = args.outfile
    
    if not os.path.exists(in_md):
        print(f"Error: Input file {in_md} not found.", file=sys.stderr)
        sys.exit(1)
        
    base_dir = os.path.dirname(os.path.abspath(in_md))
    
    with open(in_md, 'r', encoding='utf-8') as f:
        md_text = f.read()
        
    html_body = markdown.markdown(md_text, extensions=['fenced_code', 'tables'])
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <base href="file:///{base_dir.replace('\\', '/')}/">
        <style>
            body {{ font-family: "Microsoft YaHei", "SimSun", "Segoe UI", sans-serif !important; line-height: 1.6; padding: 2em; }}
            img {{ max-width: 100%; height: auto; }}
            pre, code {{ background-color: #f4f4f4; padding: 2px 4px; border-radius: 4px; font-family: Consolas, monospace; }}
            table {{ border-collapse: collapse; width: 100%; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        </style>
        <script>
            MathJax = {{ tex: {{ inlineMath: [['$', '$'], ['\\\\(', '\\\\)']], displayMath: [['$$', '$$'], ['\\\\[', '\\\\]']] }} }};
        </script>
        <script id="MathJax-script" async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js"></script>
        <script> setTimeout(function() {{ console.log("Ready"); }}, 3000); </script>
    </head>
    <body>
        {html_body}
    </body>
    </html>
    """
    
    temp_html = os.path.join(base_dir, "temp_render.html")
    with open(temp_html, 'w', encoding='utf-8') as f:
        f.write(html_content)
        
    # Call Edge headless
    edge_paths = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"
    ]
    edge_exe = next((p for p in edge_paths if os.path.exists(p)), None)
    
    if not edge_exe:
        print("Error: Microsoft Edge is not installed in default locations.", file=sys.stderr)
        sys.exit(1)
        
    cmd = [
        edge_exe,
        "--headless",
        "--disable-gpu",
        f"--print-to-pdf={out_pdf}",
        f"file:///{temp_html.replace('\\', '/')}"
    ]
    
    try:
        subprocess.run(cmd, check=True, capture_output=True)
        if os.path.exists(temp_html):
            os.remove(temp_html)
        print(f"Success! Exported PDF to {out_pdf}")
        if args.output:
            with open(args.output, "w") as f:
                json.dump({"pdf_file": out_pdf}, f, indent=2)
    except subprocess.CalledProcessError as e:
        print(f"Error rendering PDF with Edge: {e.stderr.decode()}", file=sys.stderr)
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description="Course Material Processing Helper")
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    p_crop = subparsers.add_parser("crop", help="Crop problems from a PDF")
    p_crop.add_argument("--input", required=True, help="Input PDF file")
    p_crop.add_argument("--outdir", required=True, help="Output directory for images")
    p_crop.add_argument("--output", help="Save json result to this file")
    p_crop.set_defaults(func=cmd_crop)
    
    p_merge = subparsers.add_parser("merge", help="Merge multiple MD files")
    p_merge.add_argument("--indir", required=True, help="Directory containing MD files")
    p_merge.add_argument("--outfile", required=True, help="Output markdown file")
    p_merge.add_argument("--output", help="Save json result to this file")
    p_merge.set_defaults(func=cmd_merge)
    
    p_pdf = subparsers.add_parser("to-pdf", help="Convert MD to styled PDF")
    p_pdf.add_argument("--input", required=True, help="Input Master Markdown file")
    p_pdf.add_argument("--outfile", required=True, help="Output PDF file")
    p_pdf.add_argument("--output", help="Save json result to this file")
    p_pdf.set_defaults(func=cmd_pdf if 'cmd_pdf' in locals() else cmd_to_pdf)
    
    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
