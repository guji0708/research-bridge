# -*- coding: utf-8 -*-
"""http_server.py 本地端到端测试（需服务已在 127.0.0.1:8000 运行）"""
import json
import urllib.request

BASE = 'http://127.0.0.1:8000'


def call(method, path, payload=None):
    data = json.dumps(payload, ensure_ascii=False).encode('utf-8') if payload is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    if data:
        req.add_header('Content-Type', 'application/json')
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, json.loads(resp.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode('utf-8'))


fails = []

# 1. GET / 工具列表
st, d = call('GET', '/')
ok = st == 200 and d.get('tool_count') == 13
print('[1] GET / ->', st, 'tool_count =', d.get('tool_count'), 'OK' if ok else 'FAIL')
if not ok:
    fails.append('GET /')

# 2. POST / 简单REST - term_lookup
st, d = call('POST', '/', {'tool': 'term_lookup', 'parameters': {'query': '自组装'}})
rows = d.get('result', []) if isinstance(d.get('result'), list) else []
ok = st == 200 and d.get('status') == 'ok' and len(rows) > 0
print('[2] POST / term_lookup 自组装 ->', st, 'rows =', len(rows), 'OK' if ok else 'FAIL')
if ok:
    m = rows[0]
    print('    ', m.get('src_term'), '(', m.get('src_field'), ') <->', m.get('target_term'), '(', m.get('target_field'), ')')
else:
    fails.append('term_lookup')

# 3. POST / 金牌案例
st, d = call('POST', '/', {'tool': 'get_gold_cases', 'parameters': {'combo_or_query': '3min'}})
golds = d.get('result', []) if isinstance(d.get('result'), list) else []
ok = st == 200 and len(golds) > 0
print('[3] POST / get_gold_cases 3min ->', st, 'gold =', len(golds), 'OK' if ok else 'FAIL')
if ok:
    print('    ', golds[0].get('gold_id'), golds[0].get('title', '')[:40])
else:
    fails.append('get_gold_cases')

# 4. MCP initialize
st, d = call('POST', '/mcp', {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize',
                              'params': {'protocolVersion': '2024-11-05', 'capabilities': {}, 'clientInfo': {'name': 'test'}}})
ok = st == 200 and d.get('result', {}).get('serverInfo', {}).get('name') == 'research-bridge-mcp'
print('[4] POST /mcp initialize ->', st, d.get('result', {}).get('serverInfo'), 'OK' if ok else 'FAIL')
if not ok:
    fails.append('initialize')

# 5. MCP tools/list
st, d = call('POST', '/mcp', {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'})
tools = d.get('result', {}).get('tools', [])
ok = st == 200 and len(tools) == 13 and all('inputSchema' in t for t in tools)
print('[5] POST /mcp tools/list ->', st, 'tools =', len(tools), 'all have inputSchema:', all('inputSchema' in t for t in tools), 'OK' if ok else 'FAIL')
if not ok:
    fails.append('tools/list')

# 6. MCP tools/call explore
st, d = call('POST', '/mcp', {'jsonrpc': '2.0', 'id': 3, 'method': 'tools/call',
                              'params': {'name': 'explore', 'arguments': {'research_question': '多巴胺信号与强化学习的关系'}}})
content = d.get('result', {}).get('content', [{}])[0].get('text', '')
inner = json.loads(content) if content else {}
gb = inner.get('result', {}).get('gold_bridges', [])
ok = st == 200 and d.get('result', {}).get('isError') is False and len(gb) > 0
print('[6] POST /mcp tools/call explore ->', st, 'gold_bridges =', len(gb), 'OK' if ok else 'FAIL')
if ok:
    g = gb[0]
    print('    *', g.get('gold_id'), 'conf =', g.get('confidence'))
else:
    fails.append('tools/call explore')

# 7. 未知工具 → 400
st, d = call('POST', '/', {'tool': 'no_such_tool'})
ok = st == 400 and 'Unknown tool' in d.get('error', '')
print('[7] POST / unknown tool ->', st, 'OK' if ok else 'FAIL')
if not ok:
    fails.append('unknown tool handling')

print()
print('=' * 50)
print('RESULT:', 'ALL PASS' if not fails else 'FAILED: ' + ', '.join(fails))
