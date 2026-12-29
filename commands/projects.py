#!/usr/bin/env python3
"""Build the Leyyo project icon and catalog files, or register a new project."""

import argparse
import colorsys
import csv
from io import BytesIO, StringIO
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
import xml.etree.ElementTree as ET
import zlib

from glyphs import PATHS

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'catalog/projects.json'
BRAND_BLUE = '#4F46E5'
INK = '#0F172A'
MUTED = '#475569'
SLUG = re.compile(r'(?:\.github|[a-z0-9]+(?:-[a-z0-9]+)*)')
HEX = re.compile(r'#[0-9A-F]{6}')
SVG = '{http://www.w3.org/2000/svg}'


def parse_color(color):
    return tuple(int(color[index:index + 2], 16) / 255 for index in (1, 3, 5))


def linear(channel):
    return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4


def allowed_color(color):
    if not HEX.fullmatch(color):
        return False
    rgb = parse_color(color)
    hue, _, saturation = colorsys.rgb_to_hls(*rgb)
    luminance = sum(factor * linear(channel) for factor, channel in zip((.2126, .7152, .0722), rgb))
    # Keep blue, blue-violet and purple hues free for the Leyyo mark.
    return (saturation < .08 or hue * 360 < 185 or hue * 360 > 325) and 1.05 / (luminance + .05) >= 4.5


def choose_color(name, used):
    colors = []
    for hue in range(0, 360, 5):
        for lightness in (.25, .31, .37, .43):
            for saturation in (.45, .60, .75, .90):
                rgb = colorsys.hls_to_rgb(hue / 360, lightness, saturation)
                color = '#%02X%02X%02X' % tuple(round(channel * 255) for channel in rgb)
                if color not in used and allowed_color(color):
                    colors.append(color)
    if not colors:
        raise ValueError('Kullanılabilir renk kalmadı. Açıkça bir renk seçmek için --color kullanın.')
    existing = [parse_color(color) for color in used | {BRAND_BLUE}]

    def score(color):
        rgb = parse_color(color)
        distance = min(sum((a - b) ** 2 for a, b in zip(rgb, other)) for other in existing)
        return distance, zlib.crc32(f'{name}:{color}'.encode())

    return max(colors, key=score)


def validate(rows):
    names, colors = set(), set()
    for row in rows:
        name, description, color, glyph = (row[key] for key in ('name', 'description', 'color', 'glyph'))
        if len(name) > 100 or not SLUG.fullmatch(name) or name in names:
            raise ValueError(f'Geçersiz veya yinelenen proje adı: {name}')
        if not description.strip() or len(description) > 160 or '\n' in description:
            raise ValueError(f'Açıklama 1–160 karakter ve tek satır olmalı: {name}')
        if not allowed_color(color) or color in colors:
            raise ValueError(f'Renk yineleniyor, marka mavisine yakın veya beyazda düşük kontrastlı: {name} {color}')
        if glyph != 'monogram' and glyph not in PATHS:
            raise ValueError(f'Bilinmeyen simge: {glyph}')
        names.add(name)
        colors.add(color)


def svg_icon(row, slash_paths):
    name, color, glyph = (row[key] for key in ('name', 'color', 'glyph'))
    if glyph == 'monogram':
        words = name.lstrip('.').removesuffix('-mono').split('-')
        initials = (words[0][0] + words[1][0] if len(words) > 1 else words[0][:2]).upper()
        pictogram = (
            f'<text x="31" y="58" text-anchor="middle" fill="{color}" '
            f'font-family="Helvetica, sans-serif" font-weight="bold" font-size="24">{initials}</text>'
        )
    else:
        pictogram = (
            f'<path transform="translate(7 26)" d="{PATHS[glyph]}" fill="none" stroke="{color}" '
            'stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    first, second = slash_paths
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100" '
        f'role="img" aria-label="{name}">\n'
        f'  <title>{name}</title>\n'
        f'  <rect x="2.5" y="2.5" width="95" height="95" rx="23.5" fill="#FFFFFF" stroke="{color}" stroke-width="5"/>\n'
        f'  {pictogram}\n'
        '  <g transform="translate(57 35) scale(.5)">\n'
        f'    <path d="{first}" fill="{BRAND_BLUE}"/>\n'
        f'    <path d="{second}" fill="{color}"/>\n'
        '  </g>\n'
        '</svg>\n'
    )


def register_pdf_fonts():
    import os
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    locations = [
        (os.environ.get('LEYYO_PDF_REGULAR_FONT'), os.environ.get('LEYYO_PDF_BOLD_FONT')),
        ('/System/Library/Fonts/Supplemental/Arial.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf'),
        ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),
        ('/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf',
         '/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf'),
        ('C:/Windows/Fonts/arial.ttf', 'C:/Windows/Fonts/arialbd.ttf'),
    ]
    for regular, bold in locations:
        if regular and bold and Path(regular).is_file() and Path(bold).is_file():
            pdfmetrics.registerFont(TTFont('Leyyo-Regular', regular))
            pdfmetrics.registerFont(TTFont('Leyyo-Bold', bold))
            return
    raise ValueError('PDF yazı tiplerini LEYYO_PDF_REGULAR_FONT ve LEYYO_PDF_BOLD_FONT ile belirtin.')


def pdf_catalog(rows, icons):
    from reportlab.graphics import renderPDF
    from reportlab.lib.colors import HexColor
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.platypus import Paragraph
    from svglib.svglib import svg2rlg
    from xml.sax.saxutils import escape

    register_pdf_fonts()
    buffer = BytesIO()
    canvas = Canvas(buffer, pagesize=A4, invariant=True, pageCompression=True)
    canvas.setTitle('Leyyo proje kataloğu')
    canvas.setAuthor('Leyyo')
    canvas.setSubject('Proje ikonları, ana renkler ve kısa açıklamalar')
    width, height = A4
    margin, gutter = 36, 12
    card_width = (width - 2 * margin - gutter) / 2
    card_height = 87
    description_style = ParagraphStyle('Description', fontName='Leyyo-Regular', fontSize=8.5,
                                       leading=11, textColor=HexColor(MUTED))
    title_style = ParagraphStyle('Project', fontName='Leyyo-Bold', fontSize=10.4,
                                 leading=12, textColor=HexColor(INK), splitLongWords=True)
    logo = svg2rlg(str(ROOT / 'branding/leyyo-logo-light.svg'))

    def text(x, y, value, size, color, bold=False, right=False):
        canvas.setFillColor(HexColor(color))
        canvas.setFont('Leyyo-Bold' if bold else 'Leyyo-Regular', size)
        draw = canvas.drawRightString if right else canvas.drawString
        draw(x, y, value)

    def vector(drawing, x, y, target_width):
        canvas.saveState()
        factor = target_width / drawing.width
        canvas.translate(x, y)
        canvas.scale(factor, factor)
        renderPDF.draw(drawing, canvas, 0, 0)
        canvas.restoreState()

    def paragraph(value, style, x, top, max_height):
        item = Paragraph(escape(value), style)
        _, used = item.wrap(card_width - 75, max_height)
        if used > max_height:
            raise ValueError(f'Katalog kartına sığmayan metin: {value}')
        item.drawOn(canvas, x, top - used)
        return used

    page_size = 14
    pages = (len(rows) + page_size - 1) // page_size
    for page, offset in enumerate(range(0, len(rows), page_size), 1):
        block = rows[offset:offset + page_size]
        canvas.setFillColor(HexColor('#F4F6FA'))
        canvas.rect(0, 0, width, height, fill=1, stroke=0)
        vector(logo, margin, height - 61, 70)
        text(margin, height - 101, 'Proje kataloğu', 31, INK, bold=True)
        text(margin, height - 122, f'{len(rows)} proje  /  İkonlar, ana renkler ve kısa açıklamalar', 10, MUTED)
        for index, row in enumerate(block):
            column, line = index % 2, index // 2
            x = margin + column * (card_width + gutter)
            top = height - 145 - line * (card_height + 5)
            canvas.setFillColor(HexColor('#FFFFFF'))
            canvas.roundRect(x, top - card_height, card_width, card_height, 11, fill=1, stroke=0)
            vector(svg2rlg(BytesIO(icons[row['name']].encode())), x + 11, top - 66, 48)
            left = x + 66
            title_height = paragraph(row['name'], title_style, left, top - 15, 24)
            paragraph(row['description'], description_style, left, top - 18 - title_height,
                      43 - title_height + 12)
            text(left, top - 72, row['color'], 7.6, row['color'], bold=True)
        canvas.setStrokeColor(HexColor('#DCE3EF'))
        canvas.line(margin, 31, width - margin, 31)
        text(margin, 17, 'LEYYO  /  Platform', 8, MUTED)
        text(width - margin, 17, f'{page} / {pages}', 8, MUTED, right=True)
        canvas.showPage()
    canvas.save()
    return buffer.getvalue()


def write(path, data):
    if path.exists() and path.read_bytes() == data:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
        try:
            handle.write(data)
            handle.close()
            temp.chmod(0o644)
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)


def readme_with_icon_grid(readme, rows):
    start = '<!-- project-icons:start -->'
    end = '<!-- project-icons:end -->'
    before, _, remainder = readme.partition(start)
    _, _, after = remainder.partition(end)
    if readme.count(start) != 1 or remainder.count(end) != 1:
        raise ValueError('README ikon ızgarasının başlangıç ve bitiş işaretleri eksik veya yineleniyor.')

    grid = ['<table>']
    columns = 5
    for offset in range(0, len(rows), columns):
        grid.append('  <tr>')
        for row in rows[offset:offset + columns]:
            name = row['name']
            label = name.removesuffix('-mono')
            grid.append(
                f'    <td align="center" width="124"><a href="https://github.com/leyyo-dev/{name}">'
                f'<img src="icons/{name}.svg" width="56" height="56" alt="{label} on GitHub"></a><br>'
                f'<sub>{label}</sub></td>'
            )
        grid.append('  </tr>')
    grid.append('</table>')
    return before + start + '\n' + '\n'.join(grid) + '\n' + end + after


def build(rows):
    rows.sort(key=lambda row: row['name'])
    validate(rows)
    mark = ET.parse(ROOT / 'branding/leyyo-mark-light.svg')
    slash_paths = [path.attrib['d'] for path in mark.findall(f'.//{SVG}path')]
    if len(slash_paths) != 2:
        raise ValueError('Leyyo işareti tam iki SVG path içermeli.')
    icons = {row['name']: svg_icon(row, slash_paths) for row in rows}
    readme = ROOT / 'README.md'
    updated_readme = readme_with_icon_grid(readme.read_text(encoding='utf-8'), rows)

    table = ['# Projeler', '', f'{len(rows)} proje. [PDF kataloğu](leyyo-proje-katalogu.pdf).', '',
             '| İkon | Proje | Ana renk | Açıklama |', '| --- | --- | --- | --- |']
    palette = StringIO()
    writer = csv.writer(palette, lineterminator='\n')
    writer.writerow(['Proje', 'Ana renk', 'Açıklama'])
    for row in rows:
        name, color, description = (row[key] for key in ('name', 'color', 'description'))
        safe = description.replace('|', '&#124;').replace('<', '&lt;')
        table.append(
            f'| <img src="../icons/{name}.svg" width="38" alt="{name}"> '
            f'| [{name}](https://github.com/leyyo-dev/{name}) | `{color}` | {safe} |'
        )
        writer.writerow([name, color, description])
    pdf = pdf_catalog(rows, icons)
    for name, icon in icons.items():
        write(ROOT / 'icons' / f'{name}.svg', icon.encode())
    write(readme, updated_readme.encode())
    write(ROOT / 'catalog/colors.csv', palette.getvalue().encode('utf-8-sig'))
    write(ROOT / 'docs/projects.md', ('\n'.join(table) + '\n').encode())
    write(ROOT / 'docs/leyyo-proje-katalogu.pdf', pdf)
    write(CATALOG, (json.dumps(rows, ensure_ascii=False, indent=2) + '\n').encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('build', help='Kayıtlı projelerin ikon ve katalog dosyalarını üret.')
    add = commands.add_parser('add', help='Yeni bir proje, renk ve ikon ekle.')
    add.add_argument('name')
    add.add_argument('description')
    add.add_argument('--color', help='Ana renk. Belirtilmezse otomatik seçilir.')
    add.add_argument('--glyph', choices=sorted(PATHS) + ['monogram'], default='monogram',
                     help='Hazır bir simge. Varsayılan, proje adından türetilen harflerdir.')
    args = parser.parse_args()
    try:
        rows = json.loads(CATALOG.read_text(encoding='utf-8'))
        if args.command == 'add':
            used = {row['color'] for row in rows}
            color = args.color.upper() if args.color else choose_color(args.name, used)
            rows.append({'name': args.name, 'description': args.description.strip(),
                         'color': color, 'glyph': args.glyph})
        build(rows)
    except (OSError, ValueError) as error:
        parser.exit(1, f'Hata: {error}\n')

    if args.command == 'add':
        print(f'{args.name}: {color} → icons/{args.name}.svg')
    print(f'{len(rows)} proje: docs/leyyo-proje-katalogu.pdf')


if __name__ == '__main__':
    main()
