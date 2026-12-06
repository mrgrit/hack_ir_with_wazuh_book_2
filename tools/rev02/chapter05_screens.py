"""Chapter 5 screen order. Screen numbers come from this list. Files are in assets/screens/rev02/chapter05/."""
from rev02_common import image

ORDER = [
    # 5.2
    'ev-s1-encoded', 'discover-92057', 'discover-92057-fields',
    # 5.3
    'ev-s1-iex', 'discover-91837-fields', 'discover-31101', 'discover-31101-fields',
    # 5.4
    'ev-4104-virtualalloc', 'discover-1678',
    # 5.5
    'ev-s1-certutil', 'discover-92073-fields',
    # 5.6
    'ev-s1-winword-cmd', 'discover-winword', 'discover-92052-fields',
    # 5.7
    'discover-ch5-alerts',
]


def ref(name):
    return f'화면 5-{ORDER.index(name) + 1}'


def screen(name, caption, width=127):
    return image(f'assets/screens/rev02/chapter05/{name}.png', f'{ref(name)}. {caption}', width, role='screenshot')
