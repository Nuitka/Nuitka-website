"""Sphinx configuration for the Nuitka Commercial documentation."""

import os
import sys
from pathlib import Path

COMMERCIAL_DOCS_DIR = Path(__file__).resolve().parent
WEBSITE_ROOT = COMMERCIAL_DOCS_DIR.parent
sys.path.extend([str(COMMERCIAL_DOCS_DIR), str(WEBSITE_ROOT)])

# isort:start

# -- General configuration
# pylint: disable=redefined-builtin,unused-wildcard-import,wildcard-import
from shared_conf import *  # noqa: F403

# This is a gated docs site, not the public website.  Do not carry over the
# public blog/sitemap, absolute site root or public extra files.
project = "Nuitka Commercial Documentation"
html_title = project
html_baseurl = ""
extensions = [
    ext for ext in extensions if ext not in ("ablog", "sphinx_sitemap")  # noqa: F405
]
html_extra_path = []
extlinks = {"nuitka": ("https://nuitka.net/%s", None)}

templates_path = [
    str(COMMERCIAL_DOCS_DIR / "_templates"),
    f"{ROOT}/_templates",  # noqa: F405
]
html_static_path = [
    str(COMMERCIAL_DOCS_DIR / "_static"),
    f"{ROOT}/_static",  # noqa: F405
]
html_context = {"docs_channel": os.environ.get("DOCS_CHANNEL", "stable")}
html_css_files = ["commercial_docs.css"]
