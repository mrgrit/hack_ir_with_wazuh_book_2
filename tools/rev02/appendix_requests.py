"""Appendix Dev Tools requests (console syntax). Used by the manuscript, the screen capture and the videos.
Lines stay under about 62 characters so the manuscript code blocks do not wrap. Same ten-day range as chapters 12 and 13."""
from chapter13_requests import RANGE

HEAD = 'GET wazuh-alerts-*/_search\n{\n  "size": 0,\n  "query": { "bool": { "filter": [\n    '

ADDR = (HEAD + RANGE +
        '\n  ] } },\n  "aggs": {\n    "addr": { "filters": { "filters": {\n'
        '      "agent_ip": { "exists": { "field": "agent.ip" } },\n'
        '      "srcip": { "exists": { "field": "data.srcip" } },\n'
        '      "src_ip": { "exists": { "field": "data.src_ip" } },\n'
        '      "win": { "exists": {\n'
        '        "field": "data.win.eventdata.ipAddress" } },\n'
        '      "net": { "exists": {\n'
        '        "field": "data.network.source.ip" } },\n'
        '      "modsec": { "exists": {\n'
        '        "field": "data.transaction.remote_address" } },\n'
        '      "ar": { "exists": {\n'
        '        "field": "data.parameters.alert.data.srcip" } }\n'
        '    } } }\n  }\n}')

EVENTS = (HEAD + RANGE + ',\n    { "term": { "agent.name": "office-win01" } }'
          '\n  ] } },\n  "aggs": {\n    "channel": {\n'
          '      "terms": { "field": "data.win.system.channel",\n'
          '        "size": 8 },\n'
          '      "aggs": {\n        "event": { "terms": {\n'
          '          "field": "data.win.system.eventID",\n'
          '          "size": 12 } } } }\n  }\n}')

REQS = [('devtools-address-fields', ADDR), ('devtools-event-ids', EVENTS)]
