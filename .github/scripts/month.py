"""Render this month's public GitHub contribution calendar."""
import calendar
import re
from datetime import date
from pathlib import Path
from urllib.request import urlopen


def render(html):
    cells = re.findall(r'data-date="([\d-]+)"[^>]* id="([^"]+)"', html)
    counts = dict(re.findall(r'for="([^"]+)"[^>]*>\s*(No|[\d,]+) contributions? on', html))
    dates = {date.fromisoformat(day): key for day, key in cells}
    latest = max(dates)
    days = calendar.monthrange(latest.year, latest.month)[1]
    # Fail on incomplete data so the previous chart stays intact.
    values = []
    for day in range(1, latest.day + 1):
        count = counts[dates[latest.replace(day=day)]]
        values.append(0 if count == 'No' else int(count.replace(',', '')))

    total = sum(values)
    label = f'{total} contribution{"s" if total != 1 else ""} in {latest:%B %Y}'
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="124" font-family="sans-serif">',
        f'<title>{label}</title>',
        '<rect width="800" height="124" rx="8" fill="#0d1117"/>',
        f'<text x="26" y="34" fill="#70a5fd" font-size="18" font-weight="bold">{label}</text>',
        f'<text x="774" y="34" fill="#a9b1d6" font-size="14" text-anchor="end">Through {latest:%b %d}</text>',
    ]
    peak = max(1, max(values))
    for i in range(days):
        x = 400 + (i - (days - 1) / 2) * 24
        color = '#161b22'
        if i < len(values):
            n = values[i]
            color = ['#30363d', '#244b54', '#287b79', '#38bdae', '#7be5cf'][(4*n + peak-1)//peak]
        svg.append(f'<rect x="{x-10:g}" y="54" width="20" height="20" rx="4" fill="{color}"/>')
        svg.append(f'<text x="{x:g}" y="96" text-anchor="middle" font-size="12" fill="#a9b1d6">{i+1}</text>')
    return '\n'.join(svg + ['</svg>', ''])


if __name__ == '__main__':
    with urlopen('https://github.com/users/paradox-prakhar/contributions', timeout=30) as response:
        Path('assets/month.svg').write_text(render(response.read().decode()))
