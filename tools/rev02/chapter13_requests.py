"""Chapter 13 Dev Tools requests (console syntax). Used by the manuscript, the screen capture and the videos.
Lines stay under about 62 characters so the manuscript code blocks do not wrap."""
RANGE = ('{ "range": { "timestamp": {\n'
         '        "gte": "2026-11-28T00:00:00+09:00",\n'
         '        "lt": "2026-12-07T22:00:00+09:00" } } }')
LV5 = '{ "range": { "rule.level": { "gte": 5 } } }'
LV12 = '{ "range": { "rule.level": { "gte": 12 } } }'
IP5 = ('{ "multi_match": { "query": "10.20.30.202", "fields": [\n'
       '        "data.network.source.ip", "data.src_ip",\n'
       '        "data.srcip", "data.transaction.remote_address",\n'
       '        "data.win.eventdata.ipAddress" ] } }')
SQ = '"source": "def v = doc[\'rule.level\'].value; v * v"'
HEAD = 'GET wazuh-alerts-*/_search\n{\n  "size": 0,\n  "query": { "bool": { "filter": [\n    '

CANDIDATES = (HEAD + RANGE + ',\n    ' + LV5 +
              '\n  ] } },\n  "aggs": {\n    "src": { "terms": { "field": "data.srcip", "size": 10 } }\n  }\n}')
PROFILE = (HEAD + RANGE + ',\n    ' + IP5 +
           '\n  ] } },\n  "aggs": {\n    "lv5": {\n      "filter": ' + LV5 + ',\n      "aggs": {\n'
           '        "max_level": { "max": { "field": "rule.level" } },\n'
           '        "rules": {\n          "terms": { "field": "rule.id", "size": 20 } } } }\n  }\n}')
HIGH = (HEAD + RANGE + ',\n    ' + LV12 +
        '\n  ] } },\n  "aggs": {\n    "rules": {\n      "terms": { "field": "rule.id", "size": 10 },\n'
        '      "aggs": {\n        "host": { "terms": { "field": "agent.name" } } } }\n  }\n}')
RISK = (HEAD + RANGE + ',\n    ' + LV5 +
        '\n  ] } },\n  "aggs": {\n    "hours": {\n      "date_histogram": { "field": "timestamp",\n'
        '        "fixed_interval": "1h", "time_zone": "Asia/Seoul" },\n      "aggs": {\n'
        '        "risk": { "sum": { "script": {\n          ' + SQ + '\n        } } },\n'
        '        "top": { "bucket_sort": {\n          "sort": [ { "risk": { "order": "desc" } } ],\n'
        '          "size": 5 } } } }\n  }\n}')
TOPHOUR = (HEAD + '{ "range": { "timestamp": {\n        "gte": "2026-12-05T20:00:00+09:00",\n'
           '        "lt": "2026-12-05T21:00:00+09:00" } } },\n    ' + LV5 +
           '\n  ] } },\n  "aggs": {\n    "risk": { "sum": { "script": {\n      ' + SQ + '\n    } } },\n'
           '    "rules": {\n      "terms": { "field": "rule.id", "size": 6 },\n'
           '      "aggs": {\n        "host": { "terms": { "field": "agent.name" } } } }\n  }\n}')
REQS = [('devtools-candidates', CANDIDATES), ('devtools-profile', PROFILE), ('devtools-high', HIGH), ('devtools-risk', RISK),
        ('devtools-top-hour', TOPHOUR)]
