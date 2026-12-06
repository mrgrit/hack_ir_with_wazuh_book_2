"""Chapter 2 screen order. Screen numbers come from this list. Files are in assets/screens/rev02/chapter02/."""
from rev02_common import image

ORDER = [
    # 2.4
    'ev-filter-4625', 'ev-4625-list', 'ev-4625-details', 'discover-4625-list', 'discover-4625-fields',
    # 2.6
    'ev-4740-general', 'ev-4740-details', 'discover-60204-60115',
    # 2.7
    'ev-filter-xml-victim', 'ev-4624-victim', 'ev-4624-victim-2', 'discover-4624-type10-fields',
    # 2.8
    'discover-timeline',
]


def ref(name):
    return f'화면 2-{ORDER.index(name) + 1}'


def screen(name, caption, width=127):
    return image(f'assets/screens/rev02/chapter02/{name}.png', f'{ref(name)}. {caption}', width, role='screenshot')
