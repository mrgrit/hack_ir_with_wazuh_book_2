"""Chapter 9 screen order. Screen numbers come from this list. Files are in assets/screens/rev02/chapter09/."""
from rev02_common import image

ORDER = [
    # 9.3
    'discover-513-fields', 'discover-554-fields',
    # 9.4
    'ev-sysmon11', 'ev-1001',
    # 9.6
    'discover-ch9-alerts',
]


def ref(name):
    return f'화면 9-{ORDER.index(name) + 1}'


def screen(name, caption, width=127):
    return image(f'assets/screens/rev02/chapter09/{name}.png', f'{ref(name)}. {caption}', width, role='screenshot')
