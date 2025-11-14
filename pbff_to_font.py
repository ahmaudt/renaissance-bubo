#!/usr/bin/env python3

###############################################################################
#                                                                             #
#      Converts pbff files to pebble font files or TrueType fonts (TTF)      #
#                                                                             #
###############################################################################

from lib.pbff import Font
from lib.ttf_generator import TTFGenerator
import argparse
import json
import os
import re
import string
import sys
import unicodedata

# Copyright (c) 2017 jneubrand
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.


def extract_font_info(filename):
    """Extract font name, size, and style from filename"""
    basename = os.path.basename(filename).replace('.pbff', '')

    # Try to extract size and bold info
    # Pattern: name_size or name_size_bold
    match = re.match(r'(.+?)_(\d+)(.*)', basename)
    if match:
        name = match.group(1).replace('_', ' ').title()
        size = int(match.group(2))
        bold = 'bold' in match.group(3).lower()
        return name, size, bold

    # Fallback
    return basename.title(), 14, False


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Convert PBFF files to Pebble binary fonts (.pbf) or TrueType fonts (.ttf)')
    parser.add_argument('file', nargs='+',
                        help='pbff file(s) to be parsed')
    parser.add_argument('-f', '--format',
                        choices=['pbf', 'ttf-bitmap', 'ttf-vector', 'all'],
                        default='pbf',
                        help='Output format: pbf (Pebble binary), ttf-bitmap (TTF with bitmaps), '
                             'ttf-vector (TTF with traced vectors), or all (generate all formats)')
    parser.add_argument('-o', '--output-dir',
                        default='fonts',
                        help='Output directory (default: fonts)')
    parser.add_argument('--no-simplify',
                        action='store_true',
                        help='Disable contour simplification for vector TTF (more detail, larger file)')

    a = parser.parse_args()

    if not os.path.isdir(a.output_dir):
        os.mkdir(a.output_dir)

    for f in a.file:
        print(f"\nProcessing {f}...")

        with open(f, 'r') as fh:
            font = Font(fh)

        # Extract font information from filename
        font_name, font_size, is_bold = extract_font_info(f)
        basename = os.path.basename(f).replace('.pbff', '')

        # Generate requested formats
        formats_to_generate = []
        if a.format == 'all':
            formats_to_generate = ['pbf', 'ttf-bitmap', 'ttf-vector']
        else:
            formats_to_generate = [a.format]

        for fmt in formats_to_generate:
            if fmt == 'pbf':
                # Generate Pebble binary format
                output_path = os.path.join(a.output_dir, basename + '.pbf')
                with open(output_path, 'wb') as out:
                    font.output_font(out)
                print(f"  ✓ Generated Pebble binary font: {output_path}")

            elif fmt == 'ttf-bitmap':
                # Generate bitmap TTF
                output_path = os.path.join(a.output_dir, basename + '_bitmap.ttf')
                generator = TTFGenerator(font, font_name, font_size, is_bold)
                generator.generate_bitmap_ttf(output_path)
                print(f"  ✓ Generated bitmap TTF: {output_path}")

            elif fmt == 'ttf-vector':
                # Generate vector-traced TTF
                output_path = os.path.join(a.output_dir, basename + '_vector.ttf')
                generator = TTFGenerator(font, font_name, font_size, is_bold)
                generator.generate_vector_ttf(output_path, simplify=not a.no_simplify)
                print(f"  ✓ Generated vector-traced TTF: {output_path}")

    print(f"\n✓ All done! Fonts saved to {a.output_dir}/")
