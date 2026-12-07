"""Chapter 12 screen order. Screen numbers come from this list. Files are in assets/screens/rev02/chapter12/."""
from rev02_common import image

ORDER = [
    # 12.1
    'discover-all', 'devtools-fieldcaps',
    # 12.2
    'discover-ip', 'devtools-count',
    # 12.3
    'discover-pc01', 'discover-win',
    # 12.4
    'devtools-terms', 'devtools-all-terms',
    # 12.5
    'devtools-hours', 'devtools-brute',
]


def ref(name):
    return f'화면 12-{ORDER.index(name) + 1}'


def screen(name, caption, width=127):
    return image(f'assets/screens/rev02/chapter12/{name}.png', f'{ref(name)}. {caption}', width, role='screenshot')
