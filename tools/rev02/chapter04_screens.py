"""Chapter 4 screen order. Screen numbers come from this list. Files are in assets/screens/rev02/chapter04/."""
from rev02_common import image

ORDER = [
    # 4.2
    'ev-7045', 'ev-4697', 'discover-7045', 'discover-7045-fields', 'discover-4697',
    # 4.3
    'ev-4698', 'ev-sysmon1-task', 'discover-4698', 'discover-4698-fields', 'discover-92205-fields',
    # 4.4
    'ev-sysmon13-run', 'discover-run', 'discover-92302-fields', 'discover-92041-fields',
    # 4.5
    'discover-ch4-alerts',
]


def ref(name):
    return f'화면 4-{ORDER.index(name) + 1}'


def screen(name, caption, width=127):
    return image(f'assets/screens/rev02/chapter04/{name}.png', f'{ref(name)}. {caption}', width, role='screenshot')
