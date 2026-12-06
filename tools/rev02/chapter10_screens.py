"""Chapter 10 screen order. Screen numbers come from this list. Files are in assets/screens/rev02/chapter10/."""
from rev02_common import image

ORDER = [
    # 10.2
    'discover-agent-stop', 'discover-gap',
    # 10.3
    'agents-disconnected', 'discover-504',
    # 10.4
    'discover-ssh-ar',
    # 10.6
    'discover-ch10-alerts',
]


def ref(name):
    return f'화면 10-{ORDER.index(name) + 1}'


def screen(name, caption, width=127):
    return image(f'assets/screens/rev02/chapter10/{name}.png', f'{ref(name)}. {caption}', width, role='screenshot')
