"""Wedding Gallery Toolkit — gallery automation + image quality checker."""
from .duplicates import find_duplicate_groups
from .gallery import organise
from .quality import ImageReport, analyse_image, scan_folder
from .report import write_csv, write_html

__version__ = "0.1.0"
__all__ = ["ImageReport", "analyse_image", "scan_folder",
           "find_duplicate_groups", "organise", "write_csv", "write_html",
           "__version__"]
