"""
FunctionGraph 部署入口 — 研探号 MCP 工具服务

使用方法：
1. 将此文件 + server.py + scholar_search.py + knowledge_base/ 打包为 ZIP
2. 在华为云 FunctionGraph 创建 Python 函数，上传 ZIP
3. 设置 handler 为 fg_handler.handler
4. 添加 HTTP 触发器，获取调用 URL
5. 在 AgentArts 中创建 MCP 服务，填入此 URL

调用格式（HTTP POST JSON）：
{
  "tool": "term_lookup",           // 工具名
  "parameters": {"query": "自组装", "top_k": 10}  // 工具参数
}

返回格式：
{
  "result": { ... },              // 工具返回值
  "status": "ok"
}

或错误：
{
  "error": "...",
  "status": "error"
}
"""
import json
import os
import sys

# 确保能找到同目录下的模块和知识库
CODE_DIR = os.path.dirname(os.path.abspath(__file__))
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

# 导入我们的核心服务模块
import server as bridge_server
import scholar_search as scholar

# ============ 工具分发表 ============
# 每个工具名 → (函数引用, 参数列表)
# AgentArts 调用时传入 tool + parameters，这里负责分发

TOOLS = {
    # --- server.py 的 7 个工具 ---
    'term_lookup':       bridge_server.lookup_term,
    'cross_field_map':   bridge_server.cross_field_map,
    'find_analogies':    bridge_server.find_analogies,
    'search_cases':      bridge_server.search_cases,
    'explore':           bridge_server.explore,
    'get_stats':         bridge_server.get_stats,
    'get_gold_cases':    bridge_server.get_gold_cases,

    # --- scholar_search.py 的 6 个工具 ---
    'search_arxiv':              scholar.search_arxiv,
    'search_semantic_scholar':   scholar.search_semantic_scholar,
    'search_pubmed':             scholar.search_pubmed,
    'cross_discipline_search':   scholar.cross_discipline_search,
    'get_paper_abstract':        scholar.get_paper_abstract,
    'find_bridge_papers':        scholar.find_bridge_papers,
}

# 工具元数据（供 AgentArts 注册时填写工具描述）
TOOL_META = {
    'term_lookup': {
        'description': '查找某个术语在术语映射表中的跨学科对应概念。输入query（术语关键词），返回相关映射列表。',
        'params': {'query': 'string', 'top_k': 'int, default=10'}
    },
    'cross_field_map': {
        'description': '查找两个学科之间所有已知的术语映射。输入source_field和target_field，返回桥接映射列表。',
        'params': {'source_field': 'string', 'target_field': 'string', 'top_k': 'int, default=10'}
    },
    'find_analogies': {
        'description': '基于问题描述查找类比性的跨学科桥接案例。输入problem_text，返回最相关的桥接案例。',
        'params': {'problem_text': 'string', 'top_k': 'int, default=5'}
    },
    'search_cases': {
        'description': '按学科领域检索桥接案例库。输入from_field和to_field（可选），返回匹配的案例。',
        'params': {'from_field': 'string, optional', 'to_field': 'string, optional', 'top_k': 'int, default=5'}
    },
    'explore': {
        'description': '综合探索：对研究问题执行完整的多步桥接发现流程。输入research_question，返回术语桥接+案例+金牌桥接+假设。',
        'params': {'research_question': 'string', 'top_k': 'int, default=5'}
    },
    'get_gold_cases': {
        'description': '获取预验证的金牌桥接案例。输入combo("3min"/"5min"/"industrial"/"academic")或关键词，返回金牌案例列表。',
        'params': {'combo_or_query': 'string, default=""', 'top_k': 'int, default=12'}
    },
    'get_stats': {
        'description': '获取知识库统计信息：术语映射数、案例数、金牌案例数、学科覆盖。',
        'params': {}
    },
    'search_arxiv': {
        'description': '在arXiv预印本库中搜索论文（免费、无需API Key）。',
        'params': {'query': 'string', 'max_results': 'int, default=5'}
    },
    'search_semantic_scholar': {
        'description': '在Semantic Scholar中搜索论文（2亿篇，免费档限速100次/5分钟）。',
        'params': {'query': 'string', 'max_results': 'int, default=5'}
    },
    'search_pubmed': {
        'description': '在PubMed中搜索生物医学文献（3600万篇，免费、无需API Key）。',
        'params': {'query': 'string', 'max_results': 'int, default=5'}
    },
    'cross_discipline_search': {
        'description': '跨学科论文搜索：给定两个学科的检索式，查找同时涉及两者的论文（桥接论文）。',
        'params': {'query_a': 'string', 'query_b': 'string', 'max_results': 'int, default=5'}
    },
    'get_paper_abstract': {
        'description': '获取论文摘要全文。',
        'params': {'paper_id': 'string', 'source': 'string: arxiv/s2/pubmed'}
    },
    'find_bridge_papers': {
        'description': '查找桥接论文：给定一个学科关键词，在其他学科的文献中找到研究同一问题的论文。',
        'params': {'keyword': 'string', 'max_results': 'int, default=5'}
    },
}


def handler(event, context):
    """
    FunctionGraph 入口函数。
    event: HTTP 请求事件，body 字段包含 JSON 格式的工具调用请求。
    context: FunctionGraph 运行时上下文。
    """
    # 解析请求体
    try:
        if isinstance(event.get('body'), str):
            body = json.loads(event['body'])
        else:
            body = event.get('body', {})
    except (json.JSONDecodeError, KeyError):
        return _response(400, {'error': 'Invalid JSON body', 'status': 'error'})

    # 如果请求的是工具列表（AgentArts 注册时可能调用）
    if event.get('httpMethod', event.get('method', '')) == 'GET' or body.get('action') == 'list_tools':
        return _response(200, {
            'tools': list(TOOLS.keys()),
            'meta': TOOL_META,
            'status': 'ok'
        })

    tool_name = body.get('tool', '')
    params = body.get('parameters', body.get('params', {}))

    # 分发到对应工具
    tool_fn = TOOLS.get(tool_name)
    if tool_fn is None:
        return _response(400, {
            'error': f'Unknown tool: {tool_name}. Available: {list(TOOLS.keys())}',
            'status': 'error'
        })

    try:
        result = tool_fn(**params) if isinstance(params, dict) else tool_fn(params)
        return _response(200, {'result': result, 'status': 'ok'})
    except TypeError as e:
        return _response(400, {'error': f'Parameter error: {str(e)}', 'status': 'error'})
    except Exception as e:
        return _response(500, {'error': str(e), 'status': 'error'})


def _response(status_code, body_dict):
    """构造 HTTP 响应"""
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
            'Access-Control-Allow-Headers': 'Content-Type'
        },
        'body': json.dumps(body_dict, ensure_ascii=False, default=str)
    }


# ============ 本地测试入口 ============
if __name__ == '__main__':
    """本地测试：python fg_handler.py"""
    print('=' * 60)
    print('研探号 MCP 工具服务 — 本地测试')
    print('=' * 60)

    # 测试1: 工具列表
    test_event = {'httpMethod': 'GET'}
    resp = handler(test_event, None)
    data = json.loads(resp['body'])
    print(f'\n[GET /] 返回 {len(data["tools"])} 个工具:')
    for t in data['tools']:
        desc = data['meta'][t]['description'][:50]
        print(f'  {t:30s} {desc}...')

    # 测试2: 术语查找
    print('\n[POST] tool=term_lookup, query=自组装')
    resp = handler({'body': json.dumps({'tool': 'term_lookup', 'parameters': {'query': '自组装'}})}, None)
    data = json.loads(resp['body'])
    if data['status'] == 'ok':
        for m in data['result'][:3]:
            print(f'  {m.get("src_term","")} ({m.get("src_field","")}) ↔ {m.get("target_term","")} ({m.get("target_field","")})')

    # 测试3: 金牌案例
    print('\n[POST] tool=get_gold_cases, combo=3min')
    resp = handler({'body': json.dumps({'tool': 'get_gold_cases', 'parameters': {'combo_or_query': '3min'}})}, None)
    data = json.loads(resp['body'])
    if data['status'] == 'ok':
        for g in data['result']:
            print(f'  {g.get("gold_id","")} {g.get("title","")}')

    # 测试4: 综合探索
    print('\n[POST] tool=explore, question=多巴胺信号与强化学习的关系')
    resp = handler({'body': json.dumps({'tool': 'explore', 'parameters': {'research_question': '多巴胺信号与强化学习的关系'}})}, None)
    data = json.loads(resp['body'])
    if data['status'] == 'ok':
        r = data['result']
        print(f'  术语桥接: {len(r.get("term_bridges",[]))} 条')
        print(f'  桥接案例: {len(r.get("case_bridges",[]))} 个')
        print(f'  金牌桥接: {len(r.get("gold_bridges",[]))} 个')
        for g in r.get('gold_bridges', [])[:2]:
            print(f'    ★ {g.get("gold_id","")} {g.get("title","")} conf={g.get("confidence",0)}')

    # 测试5: PubMed搜索
    print('\n[POST] tool=search_pubmed, query=drug delivery nanoparticles')
    resp = handler({'body': json.dumps({'tool': 'search_pubmed', 'parameters': {'query': 'drug delivery nanoparticles', 'max_results': 3}})}, None)
    data = json.loads(resp['body'])
    if data['status'] == 'ok':
        for p in data['result'].get('papers', [])[:2]:
            print(f'  {p.get("title","")[:60]}')

    print('\n' + '=' * 60)
    print('全部测试完成。如需在 FunctionGraph 部署，请打包以下文件为 ZIP：')
    print('  fg_handler.py (本文件)')
    print('  server.py')
    print('  scholar_search.py')
    print('  knowledge_base/ (整个目录)')
    print('=' * 60)
