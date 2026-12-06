"""Chapter 8 screen order. Screen numbers come from this list. Files are in assets/screens/rev02/chapter08/."""
from rev02_common import image

ORDER = [
    # 8.2
    'sca-overview',
    # 8.3
    'sca-pc-failed', 'sca-lsass', 'sca-logsize',
    # 8.4
    'ev-4719', 'ev-4688', 'sca-after-pc', 'discover-4688-volume', 'discover-sca-noise',
    # 8.7
    'discover-sca-change',
]


def ref(name):
    return f'화면 8-{ORDER.index(name) + 1}'


def screen(name, caption, width=127):
    return image(f'assets/screens/rev02/chapter08/{name}.png', f'{ref(name)}. {caption}', width, role='screenshot')
