"""
研探号 MCP 工具服务 — FunctionGraph HTTP函数版
================================================
官方规范 (functiongraph_01_1442)：
- HTTP函数执行入口必须在 bootstrap 文件中设置，端口统一开放成 8000，绑定 IP 为 127.0.0.1
- 函数需要返回合法 HTTP 响应；我们直接用标准库 http.server 写响应

端点：
  GET  /        → 13个工具列表（浏览器打开即可验证部署成功）
  POST /        → 简单REST调用  {"tool":"term_lookup","parameters":{"query":"自组装"}}
  POST /mcp     → MCP JSON-RPC 2.0 协议（initialize / tools/list / tools/call / ping）
  OPTIONS *     → CORS 预检

AgentArts 自定义MCP服务直接填  https://<调用URL>/mcp  即可。
"""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

CODE_DIR = os.path.dirname(os.path.abspath(__file__))
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import server as bridge_server          # noqa: E402
import scholar_search as scholar        # noqa: E402

# ============ 工具分发表（与 fg_handler.py 完全一致） ============
TOOLS = {
    'term_lookup':              bridge_server.lookup_term,
    'cross_field_map':          bridge_server.cross_field_map,
    'find_analogies':           bridge_server.find_analogies,
    'search_cases':             bridge_server.search_cases,
    'explore':                  bridge_server.explore,
    'get_stats':                bridge_server.get_stats,
    'get_gold_cases':           bridge_server.get_gold_cases,
    'search_arxiv':             scholar.search_arxiv,
    'search_semantic_scholar':  scholar.search_semantic_scholar,
    'search_pubmed':            scholar.search_pubmed,
    'cross_discipline_search':  scholar.cross_discipline_search,
    'get_paper_abstract':       scholar.get_paper_abstract,
    'find_bridge_papers':       scholar.find_bridge_papers,
}

TOOL_META = {
    'term_lookup': {
        'description': '查找某个术语在术语映射表中的跨学科对应概念。输入query（术语关键词），返回相关映射列表。',
        'params': {'query': 'string', 'top_k': 'int, default=10'}},
    'cross_field_map': {
        'description': '查找两个学科之间所有已知的术语映射。输入source_field和target_field，返回桥接映射列表。',
        'params': {'source_field': 'string', 'target_field': 'string', 'top_k': 'int, default=10'}},
    'find_analogies': {
        'description': '基于问题描述查找类比性的跨学科桥接案例。输入problem_text，返回最相关的桥接案例。',
        'params': {'problem_text': 'string', 'top_k': 'int, default=5'}},
    'search_cases': {
        'description': '按学科领域检索桥接案例库。输入from_field和to_field（可选），返回匹配的案例。',
        'params': {'from_field': 'string, optional', 'to_field': 'string, optional', 'top_k': 'int, default=5'}},
    'explore': {
        'description': '综合探索：对研究问题执行完整的多步桥接发现流程。输入research_question，返回术语桥接+案例+金牌桥接+假设。',
        'params': {'research_question': 'string', 'top_k': 'int, default=5'}},
    'get_gold_cases': {
        'description': '获取预验证的金牌桥接案例。输入combo("3min"/"5min"/"industrial"/"academic")或关键词，返回金牌案例列表。',
        'params': {'combo_or_query': 'string, default=""', 'top_k': 'int, default=12'}},
    'get_stats': {
        'description': '获取知识库统计信息：术语映射数、案例数、金牌案例数、学科覆盖。',
        'params': {}},
    'search_arxiv': {
        'description': '在arXiv预印本库中搜索论文（免费、无需API Key）。',
        'params': {'query': 'string', 'max_results': 'int, default=5'}},
    'search_semantic_scholar': {
        'description': '在Semantic Scholar中搜索论文（2亿篇，免费档限速100次/5分钟）。',
        'params': {'query': 'string', 'max_results': 'int, default=5'}},
    'search_pubmed': {
        'description': '在PubMed中搜索生物医学文献（3600万篇，免费、无需API Key）。',
        'params': {'query': 'string', 'max_results': 'int, default=5'}},
    'cross_discipline_search': {
        'description': '跨学科论文搜索：给定两个学科的检索式，查找同时涉及两者的论文（桥接论文）。',
        'params': {'query_a': 'string', 'query_b': 'string', 'max_results': 'int, default=5'}},
    'get_paper_abstract': {
        'description': '获取论文摘要全文。',
        'params': {'paper_id': 'string', 'source': 'string: arxiv/s2/pubmed'}},
    'find_bridge_papers': {
        'description': '查找桥接论文：给定一个学科关键词，在其他学科的文献中找到研究同一问题的论文。',
        'params': {'keyword': 'string', 'max_results': 'int, default=5'}},
}

# 各工具 JSON Schema（MCP tools/list 用）
_S = {
    'term_lookup':             {'query': {'type': 'string', 'description': '术语关键词'}, 'top_k': {'type': 'integer', 'default': 10}},
    'cross_field_map':         {'source_field': {'type': 'string'}, 'target_field': {'type': 'string'}, 'top_k': {'type': 'integer', 'default': 10}},
    'find_analogies':          {'problem_text': {'type': 'string', 'description': '研究问题描述'}, 'top_k': {'type': 'integer', 'default': 5}},
    'search_cases':            {'from_field': {'type': 'string'}, 'to_field': {'type': 'string'}, 'top_k': {'type': 'integer', 'default': 5}},
    'explore':                 {'research_question': {'type': 'string', 'description': '研究问题'}, 'top_k': {'type': 'integer', 'default': 5}},
    'get_gold_cases':          {'combo_or_query': {'type': 'string', 'default': ''}, 'top_k': {'type': 'integer', 'default': 12}},
    'get_stats':               {},
    'search_arxiv':            {'query': {'type': 'string'}, 'max_results': {'type': 'integer', 'default': 5}},
    'search_semantic_scholar': {'query': {'type': 'string'}, 'max_results': {'type': 'integer', 'default': 5}},
    'search_pubmed':           {'query': {'type': 'string'}, 'max_results': {'type': 'integer', 'default': 5}},
    'cross_discipline_search': {'query_a': {'type': 'string', 'description': '学科A检索式'}, 'query_b': {'type': 'string', 'description': '学科B检索式'}, 'max_results': {'type': 'integer', 'default': 5}},
    'get_paper_abstract':      {'paper_id': {'type': 'string'}, 'source': {'type': 'string', 'enum': ['arxiv', 's2', 'pubmed']}},
    'find_bridge_papers':      {'keyword': {'type': 'string'}, 'max_results': {'type': 'integer', 'default': 5}},
}
_REQUIRED = {
    'term_lookup': ['query'], 'find_analogies': ['problem_text'], 'explore': ['research_question'],
    'search_arxiv': ['query'], 'search_semantic_scholar': ['query'], 'search_pubmed': ['query'],
    'cross_discipline_search': ['query_a', 'query_b'], 'get_paper_abstract': ['paper_id'], 'find_bridge_papers': ['keyword'],
}


def mcp_tools_schema():
    """MCP tools/list 返回的工具定义"""
    out = []
    for name, meta in TOOL_META.items():
        out.append({
            'name': name,
            'description': meta['description'],
            'inputSchema': {
                'type': 'object',
                'properties': _S.get(name, {}),
                'required': _REQUIRED.get(name, []),
            },
        })
    return out


def dispatch_tool(name, args):
    fn = TOOLS.get(name)
    if fn is None:
        raise KeyError('Unknown tool: %s' % name)
    return fn(**args) if isinstance(args, dict) else fn(args)


# ============ MCP JSON-RPC 2.0 处理 ============
def handle_mcp_rpc(rpc):
    method = rpc.get('method', '')
    rid = rpc.get('id')
    is_notification = rid is None

    if method == 'initialize':
        return {
            'jsonrpc': '2.0', 'id': rid,
            'result': {
                'protocolVersion': rpc.get('params', {}).get('protocolVersion', '2024-11-05'),
                'capabilities': {'tools': {}},
                'serverInfo': {'name': 'research-bridge-mcp', 'version': '1.0.0'},
            },
        }
    if method == 'notifications/initialized':
        return None  # 通知无需响应
    if method == 'tools/list':
        return {'jsonrpc': '2.0', 'id': rid, 'result': {'tools': mcp_tools_schema()}}
    if method == 'tools/call':
        params = rpc.get('params', {}) or {}
        name = params.get('name', '')
        args = params.get('arguments', {}) or {}
        try:
            result = dispatch_tool(name, args)
            payload = json.dumps({'status': 'ok', 'result': result}, ensure_ascii=False, default=str)
            return {'jsonrpc': '2.0', 'id': rid,
                    'result': {'content': [{'type': 'text', 'text': payload}], 'isError': False}}
        except Exception as e:  # 工具级错误走 isError
            return {'jsonrpc': '2.0', 'id': rid,
                    'result': {'content': [{'type': 'text', 'text': 'error: %s' % e}], 'isError': True}}
    if method == 'ping':
        return {'jsonrpc': '2.0', 'id': rid, 'result': {}}
    if is_notification:
        return None
    return {'jsonrpc': '2.0', 'id': rid,
            'error': {'code': -32601, 'message': 'Method not found: %s' % method}}


# ============ HTTP 服务 ============
class Handler(BaseHTTPRequestHandler):
    server_version = 'ResearchBridgeMCP/1.0'
    protocol_version = 'HTTP/1.1'

    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers',
                         'Content-Type, Accept, MCP-Session-Id, Mcp-Session-Id, Authorization')

    def _send_json(self, code, obj, status_message=None):
        body = json.dumps(obj, ensure_ascii=False, default=str).encode('utf-8')
        self.send_response(code, status_message)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def _read_body(self):
        length = int(self.headers.get('Content-Length') or 0)
        raw = self.rfile.read(length) if length > 0 else b''
        if not raw:
            return {}
        text = raw.decode('utf-8', errors='replace')
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            raise ValueError('Invalid JSON body: %s' % text[:200])

    def do_OPTIONS(self):
        self.send_response(204, 'No Content')
        self.send_header('Content-Length', '0')
        self._cors()
        self.end_headers()

    def do_GET(self):
        try:
            if self.path.startswith('/mcp'):
                return self._send_json(405, {'jsonrpc': '2.0', 'id': None,
                                             'error': {'code': -32000, 'message': 'GET not supported, use POST'}})
            tools = list(TOOLS.keys())
            self._send_json(200, {
                'service': 'research-bridge-mcp',
                'endpoints': {'list': 'GET /', 'call': 'POST /', 'mcp': 'POST /mcp'},
                'tool_count': len(tools),
                'tools': tools,
                'meta': TOOL_META,
                'status': 'ok',
            })
        except Exception as e:
            self._send_json(500, {'error': str(e), 'status': 'error'})

    def do_POST(self):
        try:
            body = self._read_body()
            if self.path.startswith('/mcp'):
                # MCP 批量调用支持
                items = body if isinstance(body, list) else [body]
                outs = []
                for rpc in items:
                    r = handle_mcp_rpc(rpc if isinstance(rpc, dict) else {})
                    if r is not None:
                        outs.append(r)
                if not outs:
                    return self._send_json(202, {'status': 'accepted'})
                payload = outs[0] if len(outs) == 1 else outs
                return self._send_json(200, payload)

            # 简单 REST：{"tool": "...", "parameters": {...}}
            if body.get('action') == 'list_tools':
                return self._send_json(200, {'tools': list(TOOLS.keys()), 'meta': TOOL_META, 'status': 'ok'})
            name = body.get('tool', '')
            params = body.get('parameters', body.get('params', {}) or {})
            try:
                result = dispatch_tool(name, params)
                return self._send_json(200, {'result': result, 'status': 'ok'})
            except KeyError:
                return self._send_json(400, {'error': 'Unknown tool: %s. Available: %s' % (name, list(TOOLS.keys())), 'status': 'error'})
            except TypeError as e:
                return self._send_json(400, {'error': 'Parameter error: %s' % e, 'status': 'error'})
        except ValueError as e:
            return self._send_json(400, {'error': str(e), 'status': 'error'})
        except Exception as e:
            return self._send_json(500, {'error': str(e), 'status': 'error'})

    def log_message(self, fmt, *args):
        sys.stdout.write('[%s] %s\n' % (self.log_date_time_string(), fmt % args))
        sys.stdout.flush()


def main():
    # 官方规范：端口统一 8000，绑定 127.0.0.1
    host, port = '127.0.0.1', 8000
    httpd = ThreadingHTTPServer((host, port), Handler)
    print('research-bridge-mcp HTTP server listening on http://%s:%d' % (host, port), flush=True)
    print('tools: %d | endpoints: GET /  POST /  POST /mcp' % len(TOOLS), flush=True)
    httpd.serve_forever()


if __name__ == '__main__':
    main()
