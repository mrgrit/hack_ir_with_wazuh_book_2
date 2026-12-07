"""Chapter 13 screen order. Screen numbers come from this list. Files are in assets/screens/rev02/chapter13/."""
from rev02_common import image

ORDER = [
    # 13.1
    'discover-timeline', 'discover-collect',
    # 13.2
    'devtools-candidates', 'devtools-profile',
    # 13.3
    'devtools-high',
    # 13.4
    'devtools-risk', 'devtools-top-hour',
]


def ref(name):
    return f'화면 13-{ORDER.index(name) + 1}'


def screen(name, caption, width=127):
    return image(f'assets/screens/rev02/chapter13/{name}.png', f'{ref(name)}. {caption}', width, role='screenshot')
