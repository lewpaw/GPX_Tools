# GPX Tools

Collection of small scripts to work with GPX route files.

Quick start

1. Create a virtualenv and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
```

2. Run the proximity filter:

```bash
python gpx_near_me.py --in C:/GPX --lat 50.0 --lon 14.0 --distance 100 --out C:/GPX/near_me
```

The script copies GPX files that contain at least one point within the given radius (km) from the provided coordinates.

Recursive search

The script supports a `--recursive` flag to search the input directory and all subdirectories for GPX files. Example:

```bash
python gpx_near_me.py --in C:/GPX --lat 50.0 --lon 14.0 --distance 100 --out C:/GPX/near_me --recursive
```
