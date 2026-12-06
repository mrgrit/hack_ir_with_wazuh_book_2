"""Chapter 3 screen order. Screen numbers come from this list. Files are in assets/screens/rev02/chapter03/."""
from rev02_common import image

ORDER = [
    # 3.2
    'ev-4648', 'ev-4624-victim', 'discover-4624-victim', 'discover-4624-victim-fields',
    # 3.3
    'discover-4648',
    # 3.4
    'ev-4624-type9', 'discover-type9', 'discover-type9-fields',
    # 3.5
    'discover-92213', 'discover-92213-fields',
    # 3.6
    'ev-4720', 'ev-4732', 'discover-account-group', 'discover-4732-fields',
    # 3.7
    'ev-4719', 'discover-4719-fields',
]


def ref(name):
    return f'화면 3-{ORDER.index(name) + 1}'


def screen(name, caption, width=127):
    return image(f'assets/screens/rev02/chapter03/{name}.png', f'{ref(name)}. {caption}', width, role='screenshot')
