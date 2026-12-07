"""Chapter 12 Dev Tools requests (console syntax). Used by the manuscript and the screen capture (scratchpad capdev12.py)."""
RANGE = ('{ "range": { "timestamp": {\n'
         '        "gte": "2026-11-28T00:00:00+09:00",\n'
         '        "lt": "2026-12-07T22:00:00+09:00" } } }')
IPM = ('{ "multi_match": { "query": "10.20.30.202", "fields": [\n'
       '        "data.network.source.ip", "data.src_ip",\n'
       '        "data.srcip", "data.transaction.remote_address" ] } }')

FIELDCAPS = 'GET wazuh-alerts-*/_field_caps?fields=timestamp,rule.level,data.srcip'
COUNT = ('GET wazuh-alerts-*/_count\n{\n  "query": { "bool": { "filter": [\n    ' + RANGE + ',\n    ' + IPM + '\n  ] } }\n}')
TERMS = ('GET wazuh-alerts-*/_search\n{\n  "size": 0,\n  "query": { "bool": { "filter": [\n    ' + RANGE + ',\n    ' + IPM +
         '\n  ] } },\n  "aggs": {\n    "rules": { "terms": { "field": "rule.id", "size": 10 } },\n'
         '    "rule_count": { "cardinality": { "field": "rule.id" } }\n  }\n}')
ALLTERMS = ('GET wazuh-alerts-*/_search\n{\n  "size": 0,\n  "track_total_hits": true,\n  "query": { "bool": { "filter": [\n    ' + RANGE +
            '\n  ] } },\n  "aggs": {\n    "rules": { "terms": { "field": "rule.id", "size": 5 } }\n  }\n}')
HOURS = ('GET wazuh-alerts-*/_search\n{\n  "size": 0,\n  "query": { "bool": { "filter": [\n    ' + RANGE + ',\n    ' + IPM +
         '\n  ] } },\n  "aggs": {\n    "hours": { "date_histogram": { "field": "timestamp",\n'
         '      "fixed_interval": "1h", "time_zone": "Asia/Seoul",\n      "min_doc_count": 1 } }\n  }\n}')
BRUTE = ('GET wazuh-alerts-*/_search\n{\n  "size": 20,\n  "sort": [ { "timestamp": "asc" } ],\n'
         '  "_source": [ "timestamp", "rule.id", "data.srcuser" ],\n  "query": { "bool": { "filter": [\n    ' + RANGE + ',\n    ' + IPM +
         ',\n    { "terms": { "rule.id": [ "5710", "5712" ] } }\n  ] } }\n}')
REQS = [('devtools-fieldcaps', FIELDCAPS), ('devtools-count', COUNT), ('devtools-terms', TERMS), ('devtools-all-terms', ALLTERMS),
        ('devtools-hours', HOURS), ('devtools-brute', BRUTE)]
