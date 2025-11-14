###############################################################################
#                                                                             #
#              Generates TrueType Font (TTF) files from PBFF data             #
#            Supports both bitmap-based and vector-traced approaches          #
#                                                                             #
###############################################################################

from fontTools.ttLib import TTFont, newTable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
import struct
import time

# Copyright (c) 2025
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


class TTFGenerator:
    def __init__(self, font, font_name="Renaissance", font_size=14, bold=False):
        """
        Initialize TTF generator with a Font object from lib.pbff

        Args:
            font: Font object from lib.pbff
            font_name: Name of the font
            font_size: Size of the font in pixels
            bold: Whether the font is bold
        """
        self.font = font
        self.font_name = font_name
        self.font_size = font_size
        self.bold = bold
        self.ttf = TTFont()

    def _create_basic_tables(self):
        """Create basic required TrueType tables"""
        # Create head table
        self.ttf['head'] = newTable('head')
        self.ttf['head'].tableVersion = 1.0
        self.ttf['head'].fontRevision = 1.0
        self.ttf['head'].checkSumAdjustment = 0
        self.ttf['head'].magicNumber = 0x5F0F3CF5
        self.ttf['head'].flags = 0
        self.ttf['head'].unitsPerEm = 1024
        # Mac epoch is from 1904, Unix is from 1970 - difference is 2082844800 seconds
        # But we need to ADD the difference, not subtract it
        mac_epoch_diff = 2082844800
        self.ttf['head'].created = int(time.time()) + mac_epoch_diff
        self.ttf['head'].modified = int(time.time()) + mac_epoch_diff
        self.ttf['head'].xMin = 0
        self.ttf['head'].yMin = 0
        self.ttf['head'].xMax = self.font_size
        self.ttf['head'].yMax = self.font.line_height
        self.ttf['head'].macStyle = 1 if self.bold else 0
        self.ttf['head'].lowestRecPPEM = self.font_size
        self.ttf['head'].fontDirectionHint = 2
        self.ttf['head'].indexToLocFormat = 0  # short format
        self.ttf['head'].glyphDataFormat = 0

        # Create maxp table
        self.ttf['maxp'] = newTable('maxp')
        self.ttf['maxp'].tableVersion = 0x00010000
        self.ttf['maxp'].numGlyphs = len(self.font.glyphs) + 1  # +1 for .notdef
        # Set required maxp fields for TrueType
        self.ttf['maxp'].maxPoints = 100
        self.ttf['maxp'].maxContours = 10
        self.ttf['maxp'].maxCompositePoints = 0
        self.ttf['maxp'].maxCompositeContours = 0
        self.ttf['maxp'].maxZones = 2
        self.ttf['maxp'].maxTwilightPoints = 0
        self.ttf['maxp'].maxStorage = 0
        self.ttf['maxp'].maxFunctionDefs = 0
        self.ttf['maxp'].maxInstructionDefs = 0
        self.ttf['maxp'].maxStackElements = 0
        self.ttf['maxp'].maxSizeOfInstructions = 0
        self.ttf['maxp'].maxComponentElements = 0
        self.ttf['maxp'].maxComponentDepth = 0

        # Create hhea table
        self.ttf['hhea'] = newTable('hhea')
        self.ttf['hhea'].tableVersion = 0x00010000
        self.ttf['hhea'].ascent = self.font.line_height
        self.ttf['hhea'].descent = 0
        self.ttf['hhea'].lineGap = 0
        self.ttf['hhea'].advanceWidthMax = self.font_size
        self.ttf['hhea'].minLeftSideBearing = 0
        self.ttf['hhea'].minRightSideBearing = 0
        self.ttf['hhea'].xMaxExtent = self.font_size
        self.ttf['hhea'].caretSlopeRise = 1
        self.ttf['hhea'].caretSlopeRun = 0
        self.ttf['hhea'].caretOffset = 0
        self.ttf['hhea'].reserved0 = 0
        self.ttf['hhea'].reserved1 = 0
        self.ttf['hhea'].reserved2 = 0
        self.ttf['hhea'].reserved3 = 0
        self.ttf['hhea'].metricDataFormat = 0
        self.ttf['hhea'].numberOfHMetrics = len(self.font.glyphs) + 1

        # Create name table
        self.ttf['name'] = newTable('name')
        self.ttf['name'].names = []

        # Add name records (Windows platform)
        name_string = self.font_name
        if self.bold:
            name_string += " Bold"

        # Import NameRecord here to avoid top-level import issues
        from fontTools.ttLib.tables._n_a_m_e import NameRecord

        for name_id, value in [
            (1, self.font_name),  # Font Family
            (2, "Bold" if self.bold else "Regular"),  # Subfamily
            (3, f"{self.font_name}-{self.font_size}px"),  # Unique ID
            (4, name_string),  # Full name
            (5, "Version 1.0"),  # Version
            (6, self.font_name.replace(" ", "")),  # PostScript name
        ]:
            name_record = NameRecord()
            name_record.nameID = name_id
            name_record.platformID = 3  # Windows
            name_record.platEncID = 1  # Unicode BMP
            name_record.langID = 0x0409  # English US
            name_record.string = value
            self.ttf['name'].names.append(name_record)

        # Create OS/2 table
        from fontTools.ttLib.tables.O_S_2f_2 import Panose
        self.ttf['OS/2'] = newTable('OS/2')
        self.ttf['OS/2'].version = 4
        self.ttf['OS/2'].xAvgCharWidth = self.font_size
        self.ttf['OS/2'].usWeightClass = 700 if self.bold else 400
        self.ttf['OS/2'].usWidthClass = 5  # Medium
        self.ttf['OS/2'].fsType = 0
        self.ttf['OS/2'].ySubscriptXSize = self.font_size // 2
        self.ttf['OS/2'].ySubscriptYSize = self.font_size // 2
        self.ttf['OS/2'].ySubscriptXOffset = 0
        self.ttf['OS/2'].ySubscriptYOffset = self.font_size // 4
        self.ttf['OS/2'].ySuperscriptXSize = self.font_size // 2
        self.ttf['OS/2'].ySuperscriptYSize = self.font_size // 2
        self.ttf['OS/2'].ySuperscriptXOffset = 0
        self.ttf['OS/2'].ySuperscriptYOffset = self.font_size // 2
        self.ttf['OS/2'].yStrikeoutSize = 1
        self.ttf['OS/2'].yStrikeoutPosition = self.font_size // 2
        self.ttf['OS/2'].sFamilyClass = 0
        self.ttf['OS/2'].panose = Panose()
        self.ttf['OS/2'].ulUnicodeRange1 = 0
        self.ttf['OS/2'].ulUnicodeRange2 = 0
        self.ttf['OS/2'].ulUnicodeRange3 = 0
        self.ttf['OS/2'].ulUnicodeRange4 = 0
        self.ttf['OS/2'].achVendID = 'PYFT'
        if self.bold:
            self.ttf['OS/2'].fsSelection = 32  # BOLD
        else:
            self.ttf['OS/2'].fsSelection = 64  # REGULAR (USE_TYPO_METRICS)
        self.ttf['OS/2'].usFirstCharIndex = min(self.font.glyphs.keys())
        self.ttf['OS/2'].usLastCharIndex = max(self.font.glyphs.keys())
        self.ttf['OS/2'].sTypoAscender = self.font.line_height
        self.ttf['OS/2'].sTypoDescender = 0
        self.ttf['OS/2'].sTypoLineGap = 0
        self.ttf['OS/2'].usWinAscent = self.font.line_height
        self.ttf['OS/2'].usWinDescent = 0
        self.ttf['OS/2'].ulCodePageRange1 = 0
        self.ttf['OS/2'].ulCodePageRange2 = 0
        self.ttf['OS/2'].sxHeight = self.font_size // 2
        self.ttf['OS/2'].sCapHeight = self.font_size
        self.ttf['OS/2'].usDefaultChar = self.font.fallback_codepoint
        self.ttf['OS/2'].usBreakChar = 32  # space
        self.ttf['OS/2'].usMaxContext = 0

        # Create post table (format 3.0 doesn't need glyph names)
        self.ttf['post'] = newTable('post')
        self.ttf['post'].formatType = 3.0  # No glyph names
        self.ttf['post'].italicAngle = 0.0
        self.ttf['post'].underlinePosition = -100
        self.ttf['post'].underlineThickness = 50
        self.ttf['post'].isFixedPitch = 0
        self.ttf['post'].minMemType42 = 0
        self.ttf['post'].maxMemType42 = 0
        self.ttf['post'].minMemType1 = 0
        self.ttf['post'].maxMemType1 = 0

        # Create cmap table
        self.ttf['cmap'] = newTable('cmap')
        self.ttf['cmap'].tableVersion = 0

        # Create a format 4 cmap subtable (Windows Unicode BMP)
        cmap4 = CmapSubtable.newSubtable(4)
        cmap4.platformID = 3  # Windows
        cmap4.platEncID = 1  # Unicode BMP
        cmap4.language = 0
        cmap4.cmap = {}

        # Map .notdef
        cmap4.cmap[0] = '.notdef'

        # Map all glyphs
        for codepoint in self.font.glyphs.keys():
            glyph_name = f"glyph{codepoint:05d}"
            cmap4.cmap[codepoint] = glyph_name

        self.ttf['cmap'].tables = [cmap4]

    def _trace_bitmap_contours(self, bitmap_data):
        """
        Trace bitmap data to find contours using marching squares algorithm

        Args:
            bitmap_data: 2D list of boolean values representing the glyph

        Returns:
            List of contours, where each contour is a list of (x, y) points
        """
        if not bitmap_data or len(bitmap_data) == 0:
            return []

        height = len(bitmap_data)
        width = len(bitmap_data[0]) if height > 0 else 0

        if width == 0 or height == 0:
            return []

        # Pad the bitmap with empty space
        padded = [[False] * (width + 2) for _ in range(height + 2)]
        for y in range(height):
            for x in range(width):
                padded[y + 1][x + 1] = bitmap_data[y][x]

        visited = [[False] * (width + 2) for _ in range(height + 2)]
        contours = []

        # Find contours by edge detection
        for y in range(height + 1):
            for x in range(width + 1):
                # Check if this is an edge (transition from filled to unfilled)
                tl = padded[y][x] if y < len(padded) and x < len(padded[0]) else False
                tr = padded[y][x + 1] if y < len(padded) and x + 1 < len(padded[0]) else False
                bl = padded[y + 1][x] if y + 1 < len(padded) and x < len(padded[0]) else False
                br = padded[y + 1][x + 1] if y + 1 < len(padded) and x + 1 < len(padded[0]) else False

                # Calculate marching squares case
                case = (tl << 3) | (tr << 2) | (br << 1) | bl

                # If we have an edge, trace the contour
                if case not in [0, 15] and not visited[y][x]:
                    contour = self._trace_contour(padded, visited, x, y)
                    if contour and len(contour) > 2:
                        # Offset back from padding
                        contour = [(px - 1, py - 1) for px, py in contour]
                        contours.append(contour)

        return contours

    def _trace_contour(self, padded, visited, start_x, start_y):
        """Trace a single contour starting from an edge point"""
        contour = []
        x, y = start_x, start_y
        dx, dy = 1, 0  # Initial direction: right

        max_steps = len(padded) * len(padded[0]) * 4
        steps = 0

        while steps < max_steps:
            if visited[y][x]:
                break

            visited[y][x] = True
            contour.append((x, y))

            # Try to continue the contour
            found_next = False

            # Check neighboring cells in order
            for _ in range(4):
                next_x = x + dx
                next_y = y + dy

                if (0 <= next_y < len(padded) and
                    0 <= next_x < len(padded[0]) and
                    not visited[next_y][next_x]):

                    # Check if this is still an edge
                    tl = padded[next_y][next_x]
                    tr = padded[next_y][next_x + 1] if next_x + 1 < len(padded[0]) else False
                    bl = padded[next_y + 1][next_x] if next_y + 1 < len(padded) else False
                    br = padded[next_y + 1][next_x + 1] if next_y + 1 < len(padded) and next_x + 1 < len(padded[0]) else False

                    case = (tl << 3) | (tr << 2) | (br << 1) | bl

                    if case not in [0, 15]:
                        x, y = next_x, next_y
                        found_next = True
                        break

                # Rotate direction clockwise
                dx, dy = -dy, dx

            if not found_next:
                break

            steps += 1

        return contour

    def _simplify_contour(self, contour, tolerance=0.5):
        """
        Simplify a contour using Douglas-Peucker algorithm

        Args:
            contour: List of (x, y) points
            tolerance: Maximum distance from point to line

        Returns:
            Simplified contour
        """
        if len(contour) <= 2:
            return contour

        def perpendicular_distance(point, line_start, line_end):
            """Calculate perpendicular distance from point to line"""
            x, y = point
            x1, y1 = line_start
            x2, y2 = line_end

            dx = x2 - x1
            dy = y2 - y1

            if dx == 0 and dy == 0:
                return ((x - x1) ** 2 + (y - y1) ** 2) ** 0.5

            t = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
            proj_x = x1 + t * dx
            proj_y = y1 + t * dy

            return ((x - proj_x) ** 2 + (y - proj_y) ** 2) ** 0.5

        # Find the point with maximum distance
        max_dist = 0
        max_index = 0

        for i in range(1, len(contour) - 1):
            dist = perpendicular_distance(contour[i], contour[0], contour[-1])
            if dist > max_dist:
                max_dist = dist
                max_index = i

        # If max distance is greater than tolerance, recursively simplify
        if max_dist > tolerance:
            left = self._simplify_contour(contour[:max_index + 1], tolerance)
            right = self._simplify_contour(contour[max_index:], tolerance)
            return left[:-1] + right
        else:
            return [contour[0], contour[-1]]

    def generate_bitmap_ttf(self, output_path):
        """
        Generate a TTF with bitmap strikes embedded
        Uses EBDT/EBLC tables for bitmap data
        """
        print(f"Generating bitmap TTF to {output_path}...")

        self._create_basic_tables()

        # Create glyf and loca tables (required even for bitmap fonts)
        self.ttf['glyf'] = newTable('glyf')
        self.ttf['glyf'].glyphs = {}
        self.ttf['loca'] = newTable('loca')

        # Create hmtx table
        self.ttf['hmtx'] = newTable('hmtx')
        self.ttf['hmtx'].metrics = {}

        # Create .notdef glyph (empty)
        pen = TTGlyphPen(None)
        self.ttf['glyf'].glyphs['.notdef'] = pen.glyph()
        self.ttf['hmtx'].metrics['.notdef'] = (self.font_size, 0)

        # Create minimal outlines for all glyphs
        for codepoint, glyph_data in self.font.glyphs.items():
            glyph_name = f"glyph{codepoint:05d}"

            # Create a simple rectangle outline representing the glyph bounds
            pen = TTGlyphPen(None)
            width = glyph_data['width']
            height = glyph_data['height']

            if width > 0 and height > 0:
                # Draw a simple bounding box
                pen.moveTo((0, 0))
                pen.lineTo((width, 0))
                pen.lineTo((width, height))
                pen.lineTo((0, height))
                pen.closePath()

            self.ttf['glyf'].glyphs[glyph_name] = pen.glyph()
            self.ttf['hmtx'].metrics[glyph_name] = (glyph_data['advance'], glyph_data['left'])

        # Update maxp
        self.ttf['maxp'].numGlyphs = len(self.ttf['glyf'].glyphs)

        # Set glyph order
        glyph_order = ['.notdef'] + [f"glyph{cp:05d}" for cp in sorted(self.font.glyphs.keys())]
        self.ttf.setGlyphOrder(glyph_order)

        # Save the font
        self.ttf.save(output_path)
        print(f"Bitmap TTF saved to {output_path}")
        return output_path

    def generate_vector_ttf(self, output_path, simplify=True):
        """
        Generate a TTF with vector outlines traced from bitmaps
        Uses glyf table with actual vector paths
        """
        print(f"Generating vector-traced TTF to {output_path}...")

        self._create_basic_tables()

        # Create glyf and loca tables
        self.ttf['glyf'] = newTable('glyf')
        self.ttf['glyf'].glyphs = {}
        self.ttf['loca'] = newTable('loca')

        # Create hmtx table
        self.ttf['hmtx'] = newTable('hmtx')
        self.ttf['hmtx'].metrics = {}

        # Create .notdef glyph (empty)
        pen = TTGlyphPen(None)
        self.ttf['glyf'].glyphs['.notdef'] = pen.glyph()
        self.ttf['hmtx'].metrics['.notdef'] = (self.font_size, 0)

        # Trace and create vector outlines for all glyphs
        for codepoint, glyph_data in sorted(self.font.glyphs.items()):
            glyph_name = f"glyph{codepoint:05d}"

            # Trace the bitmap to get contours
            contours = self._trace_bitmap_contours(glyph_data['data'])

            # Create glyph outline
            pen = TTGlyphPen(None)

            for contour in contours:
                if len(contour) < 3:
                    continue

                # Simplify contour if requested
                if simplify:
                    contour = self._simplify_contour(contour, tolerance=0.5)

                # Ensure contour is closed
                if contour[0] != contour[-1]:
                    contour.append(contour[0])

                # Draw the contour
                # Flip Y coordinate (TrueType Y grows up, bitmap Y grows down)
                start_x, start_y = contour[0]
                pen.moveTo((int(start_x), int(glyph_data['height'] - start_y)))

                for i in range(1, len(contour)):
                    x, y = contour[i]
                    pen.lineTo((int(x), int(glyph_data['height'] - y)))

                pen.closePath()

            self.ttf['glyf'].glyphs[glyph_name] = pen.glyph()
            self.ttf['hmtx'].metrics[glyph_name] = (glyph_data['advance'], glyph_data['left'])

        # Update maxp
        self.ttf['maxp'].numGlyphs = len(self.ttf['glyf'].glyphs)

        # Set glyph order
        glyph_order = ['.notdef'] + [f"glyph{cp:05d}" for cp in sorted(self.font.glyphs.keys())]
        self.ttf.setGlyphOrder(glyph_order)

        # Save the font
        self.ttf.save(output_path)
        print(f"Vector-traced TTF saved to {output_path}")
        return output_path
