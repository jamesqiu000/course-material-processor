---
name: course-material-processor
description: >-
  Automates the processing of academic course folders. Reads directories, delegates to subagents to solve/translate problems into detailed Markdown, intelligently crops problem images, merges results, and exports a final printable PDF using Edge headless.
---

# Course Material Processor

## Overview
This skill acts as a master controller for processing raw academic course materials (like PDF assignments or tutorials). It reads a directory of PDFs, dispatches autonomous subagents to write detailed Markdown solutions, uses a helper CLI script to crop individual problems from the source PDFs, merges the outputs, and finally compiles a perfectly styled, print-ready PDF using the local Microsoft Edge engine to ensure CJK (Chinese) and MathJax (LaTeX) support.

## Dependencies
- Core agent `invoke_subagent` capabilities.
- PyMuPDF (`fitz`) and `markdown` Python packages.

## Quick Start
"Please run the course-material-processor on the `d:\桌面\流体` directory and output the final PDF to the desktop."

## Utility Scripts
The skill includes a helper script `scripts/course_cli.py` which provides three critical subcommands. **Always use `--output <json>` to capture results.**

### 1. Crop Images
Crops problem sections from a PDF based on standard numbering formats ("1.", "2.").
```bash
python scripts/course_cli.py crop --input "path/to/Homework.pdf" --outdir "path/to/images" --output "result.json"
```
**CRITICAL ERROR HANDLING:** If this command fails (exit code 1) because it cannot find standard problem numbers, **YOU MUST IMMEDIATELY STOP**, surface the error to the user, and ask for guidance. Do not silently skip or attempt to fall back to full-page crops.

### 2. Merge Markdown
Merges all Markdown files in a directory into a single master file.
```bash
python scripts/course_cli.py merge --indir "path/to/md_folder" --outfile "master.md" --output "result.json"
```

### 3. Generate PDF
Converts the merged Markdown into a styled HTML (with CSS for Chinese fonts) and prints to PDF via headless Microsoft Edge.
```bash
python scripts/course_cli.py to-pdf --input "master.md" --outfile "final.pdf" --output "result.json"
```

## Rate Limiting
N/A. This skill runs entirely locally.

## Workflow

When invoked to process a folder:

### 1. Initial Discovery
- Use `list_dir` or `run_command` to explore the provided input directory and identify all target PDFs (e.g., Homeworks, Lectures, Tutorials).

### 2. Subagent Delegation
- For each identified PDF, use `invoke_subagent` to spawn a subagent.
- Provide the subagent with the exact path to the PDF and instruct it to:
  1. Read the PDF content.
  2. Write a highly detailed Markdown file named `<PDF_Name>_Summary.md` containing the English problems, and EXTREMELY detailed, step-by-step Chinese solutions (逐步详尽解析) with proper LaTeX formulas. Do not skip any mathematical or logical intermediate steps. This is the most critical requirement.
  3. Ensure it embeds image placeholders like `![](images/<PDF_Name>_P<number>.png)` under each `## Problem <number>` heading.

### 3. Image Cropping
- Concurrently or sequentially, run the `crop` command of `course_cli.py` on each PDF.
- If the `crop` command returns an error, **STOP THE WORKFLOW** and ask the user for instructions. Do not proceed until the user responds.

### 4. Wait & Merge
- Wait for all subagents to finish generating their Markdown files.
- Run the `merge` command of `course_cli.py` to compile the master document.

### 5. Final PDF Export
- Run the `to-pdf` command of `course_cli.py` on the master document to generate the final printable PDF.
- Present the final PDF location to the user.

## Common Mistakes
- Continuing the workflow if `course_cli.py crop` exits with an error. (Always respect the strict error-handling requirement).
- Forgetting to pass `--output <file.json>` which is needed to properly parse the CLI's output.
- Running `cat` or `echo` to try and parse the CLI outputs instead of reading the JSON file.
