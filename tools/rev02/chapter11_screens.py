"""Chapter 11 screen order. Screen numbers come from this list. Files are in assets/screens/rev02/chapter11/."""
from rev02_common import image

ORDER = [
    # 11.3
    'discover-ip-all', 'discover-block',
    # 11.4
    'discover-mitre', 'mitre-overview',
    # 11.5
    'discover-high-day', 'discover-high-day2',
]


def ref(name):
    return f'화면 11-{ORDER.index(name) + 1}'


def screen(name, caption, width=127):
    return image(f'assets/screens/rev02/chapter11/{name}.png', f'{ref(name)}. {caption}', width, role='screenshot')
