# Karyotype Correlation Analysis Tool

Tool to automate karyotype characterization analysis by computing pairwise concordance between samples based on genotype calls.  
Supports single or multiple `.txt` files, optional reference files, and produces:

- An `Output.xlsx` file with formatted correlation matrices
- (Optional) correlation heatmaps
- A zipped bundle of outputs returned via a Flask-SocketIO web interface

---

## Table of Contents

1. [Overview](#overview)  
2. [Features](#features)  
3. [Input Format Requirements](#input-format-requirements)  
4. [How It Works](#how-it-works)  
5. [Web Application](#web-application)  
6. [Installation](#installation)  
7. [Running the App](#running-the-app)  
8. [Code Reference](#code-reference)  

---

## Overview

This tool is designed to automate karyotype characterization analysis by:

- Parsing one or more genotype `.txt` files (or a `.zip` bundle of `.txt` files)
- Optionally using a reference file to compare each sample against
- Merging data on a shared `Probeset ID` key
- Filtering out `NoCall` entries and `NaN`
- Calculating pairwise concordance (%) between columns
- Generating a formatted Excel workbook (`Output.xlsx`) with conditional formatting
- Optionally generating a correlation heatmap (PNG)
- Delivering results via a Flask-SocketIO web front-end as a `.zip` download

The core logic lives in the `CORRELATIONS` class (e.g., `main.py`), while the web interface is handled by `webapp.py`.

---

## Features

- Accepts either:
  - A single `.txt` file
  - A `.zip` containing multiple `.txt` files
  - A `.txt` file + reference `.txt` file
  - A `.zip` of `.txt` files + reference `.txt` file
- Calculates concordance between sample columns as **percent match** (0–100%)
- Handles `NoCall` and `NaN` entries by filtering them out before correlation
- Generates an Excel workbook with:
  - Percentages formatted to two decimal places (`XX.XX%`)
  - Conditional coloring (e.g., ≥95% green, <95% red)
  - Bold fonts and borders
- WebSocket-driven UI:
  - Real-time status messages
  - Single `.zip` archive returned to the user with all outputs

---

## Input Format Requirements

### File Types

1. Must be either:
   - A `.txt` file with the specified headers and tab-delimited format  
   **or**
   - A `.zip` file containing one or more `.txt` files

2. If using a reference file, it must also follow the exact same format as the other `.txt` files.

### Required Headers

Each `.txt` file must include at least:

1. `Probeset ID`  
2. Characterization headers:
   - The remaining columns can be any sample identifiers, but will usually be names like:  
     `KS-XXXXX_X_XXX-XXXXX.rhchp`
3. If using a reference file or a `.zip` containing multiple files, **at least one `Probeset ID` must match across all files used**.

### Additional Information

1. `.txt` files may be **filtered or unfiltered** for `NoCall`s.  
   - If filtered, it is not guaranteed that all files will have the exact same `Probeset ID`s.
2. Files are merged on `Probeset ID` **column by column**:
   - Each pair of columns is merged together by matching `Probeset ID` while retaining all IDs (matched and unmatched).
   - A mask is applied to remove rows where any column in the pair contains `NoCall`.
   - Rows with `NaN` are also removed for the pair to ensure concordance is calculated only on complete data.
3. Correlations (percent concordance) are calculated **column by column** after merge and filter.
4. If more than one header is detected in the reference file, the tool will warn the user and stop.  
   - Upload a reference file with a single header column only.

---

## Available Combinations of Uploaded Files

The following upload combinations are supported:

1. One `.txt` file  
2. One `.zip` file containing `.txt` files only  
3. One `.txt` file **and** one reference `.txt` file  
4. One `.zip` containing `.txt` files only **and** one reference `.txt` file  

---

## How It Works

### High-Level Flow

1. User uploads:
   - `file` (either `.txt` or `.zip`)
   - Optional `reference` file (`.txt`)
2. The backend:
   - Creates a unique folder for the run  
   - Saves file(s) to disk  
   - Initializes a `CORRELATIONS` instance with that folder  
3. If reference is provided:
   - Loads reference file and identifies reference column(s)  
   - Checks header constraints (must have `Probeset ID`, `Chr` for dropping, etc.)
4. For `.txt` upload:
   - Parses the single file into a combined DataFrame.
5. For `.zip` upload:
   - Unzips the contents into the folder
   - Iterates through each `.txt`, optionally sorting them by their name prefix
   - Adds each file into the combined DataFrame
6. Calls `format_excel()` to:
   - Compute correlations
   - Format and save `Output.xlsx`
7. Optionally, `generate_graph()` can be used to create a correlation heatmap.
8. All generated files are zipped and sent back to the client, and the working folder is removed.

---
