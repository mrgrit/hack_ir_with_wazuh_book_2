"""Chapter 6 screen order. Screen numbers come from this list. Files are in assets/screens/rev02/chapter06/."""
from rev02_common import image

ORDER = [
    # 6.2
    'ev-wininit12',
    # 6.3
    'ev-s10-lsass', 'discover-91815', 'discover-91815-fields', 'discover-sysmon-none',
    # 6.4
    'ev-s3-8080', 'discover-119671', 'discover-119671-fields',
    # 6.5
    'ev-s22-office-pc', 'ev-s22-invalid',
    # 6.6
    'discover-ch6-alerts',
]


def ref(name):
    return f'화면 6-{ORDER.index(name) + 1}'


def screen(name, caption, width=127):
    return image(f'assets/screens/rev02/chapter06/{name}.png', f'{ref(name)}. {caption}', width, role='screenshot')
