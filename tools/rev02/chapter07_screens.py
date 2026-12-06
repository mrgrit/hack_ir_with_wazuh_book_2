"""Chapter 7 screen order. Screen numbers come from this list. Files are in assets/screens/rev02/chapter07/."""
from rev02_common import image

ORDER = [
    # 7.3
    'ev-1102', 'ev-104', 'discover-clear', 'discover-63103-fields',
    # 7.4
    'ev-1116', 'ev-1117', 'discover-defender', 'discover-62124-fields',
    # 7.6
    'discover-ch7-alerts',
]


def ref(name):
    return f'화면 7-{ORDER.index(name) + 1}'


def screen(name, caption, width=127):
    return image(f'assets/screens/rev02/chapter07/{name}.png', f'{ref(name)}. {caption}', width, role='screenshot')
