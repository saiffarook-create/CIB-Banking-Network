#!/usr/bin/env python3
"""Report a PDF's encryption and the publisher's usage permissions. Extracts nothing.

Usage: pdf_permissions.py <pdf>
"""
import sys
from pathlib import Path

from pypdf import PdfReader
from pypdf.constants import UserAccessPermissions as P

reader = PdfReader(Path(sys.argv[1]))
print("encrypted:", reader.is_encrypted)
if reader.is_encrypted:
    result = reader.decrypt("")  # empty user password = document opens for anyone
    print("opens with empty user password:", result.name)
    perms = reader.user_access_permissions
    for flag in (P.PRINT, P.MODIFY, P.EXTRACT, P.ADD_OR_MODIFY, P.FILL_FORM_FIELDS,
                 P.EXTRACT_TEXT_AND_GRAPHICS, P.ASSEMBLE_DOC, P.PRINT_TO_REPRESENTATION):
        print(f"  {flag.name:28s} {'allowed' if perms is not None and flag in perms else 'NOT allowed'}")
print("pages:", len(reader.pages))
