"""Chapter 1 screen order. Screen numbers come from this list, so captions and in-text references
stay in step when a screen is added or moved. Files are in assets/screens/rev02/chapter01/."""
from rev02_common import image

ORDER = [
    # 1.5
    'discover-office-win01',
    # 1.6
    'core-datacenter', 'core-4f-office-desks', 'core-lab-windows-card', 'windows-screen-tab',
    'windows-start-powershell', 'windows-admin-powershell', 'powershell-identity',
    # 1.7
    'ev-start-search', 'ev-security', 'powershell-listlog',
    'ev-filter-4624', 'ev-filter-xml', 'ev-4624-filtered', 'ev-4624-find', 'ev-4624-general',
    'ev-4624-eventdata', 'ev-4624-system', 'powershell-4624',
    'ev-sysmon-log', 'ev-sysmon-filter', 'ev-sysmon-find', 'ev-sysmon-general', 'ev-sysmon-general-2',
    'ev-sysmon-eventdata', 'ev-sysmon-system', 'powershell-sysmon1', 'powershell-sysmon-xml',
    # 1.8
    'powershell-services', 'powershell-ossec-conf', 'powershell-ossec-conf-2', 'powershell-ossec-log',
    # 1.9
    'discover-sysmon-11928', 'discover-rule-62154', 'discover-62154-fields',
]


def ref(name):
    return f'화면 1-{ORDER.index(name) + 1}'


def screen(name, caption, width=127):
    return image(f'assets/screens/rev02/chapter01/{name}.png', f'{ref(name)}. {caption}', width, role='screenshot')
