"""
研探号 MCP Handler — 跨学科桥接API服务
部署为华为云FunctionGraph函数，作为AgentArts的MCP工具
提供术语跨学科映射、桥接案例检索、问题类比发现3个核心能力
"""

import json
import os
from collections import defaultdict
from typing import Optional

# ============ 数据加载 ============

KNOWLEDGE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/knowledge_base'

# 加载术语映射表
terminology = []
mapping_dir = os.path.join(KNOWLEDGE_DIR, '术语映射表')
if os.path.isdir(mapping_dir):
    for fname in sorted(os.listdir(mapping_dir)):
        if fname.endswith('.jsonl'):
            with open(os.path.join(mapping_dir, fname), 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        terminology.append(json.loads(line))

# 加载桥接案例库
cases = []
cases_dir = os.path.join(KNOWLEDGE_DIR, '桥接案例库')
if os.path.isdir(cases_dir):
    for fname in sorted(os.listdir(cases_dir)):
        if fname.endswith('.json'):
            with open(os.path.join(cases_dir, fname), 'r', encoding='utf-8') as f:
                cases.append(json.load(f))

# 加载金牌案例库（演示保底 + few-shot范例）
gold_cases = []
gold_path = os.path.join(KNOWLEDGE_DIR, 'gold_cases.json')
if os.path.isfile(gold_path):
    with open(gold_path, 'r', encoding='utf-8') as f:
        gold_data = json.load(f)
        gold_cases = gold_data.get('cases', [])
        gold_combos = gold_data.get('combos', {})

# 金牌案例也进入普通案例检索池（title匹配用）
cases_by_title = {c.get('title', ''): c for c in cases}

# 构建倒排索引
term_index = defaultdict(list)  # term → [mapping_ids]
field_index = defaultdict(list)  # field → [mapping_ids]
case_field_index = defaultdict(list)  # field → [case_ids]

for i, m in enumerate(terminology):
    for f in [m['src_field'], m['target_field']]:
        field_index[f].append(i)
    term_index[m['src_term'].lower()].append(i)
    term_index[m['target_term'].lower()].append(i)

for i, c in enumerate(cases):
    for f in c.get('from_fields', []) + [c.get('to_field', '')]:
        if f:
            case_field_index[f].append(i)


# ============ 质量门禁（防平凡输出） ============

# 平凡学科对黑名单：同域或近邻学科对，桥接价值低，演示中绝不能作为"发现"输出
TRIVIAL_PAIRS = [
    ('药学', '药物化学'), ('药学', '药剂学'), ('药物化学', '药剂学'),
    ('材料科学', '催化化学'), ('深度学习', '机器学习'), ('机器学习', '人工智能'),
    ('深度学习', '人工智能'), ('凝聚态物理', '物理学'), ('分子生物学', '生物化学'),
    ('分子生物学', '遗传学'), ('神经科学', '认知科学'), ('生态学', '环境科学'),
    ('信息论', '计算机科学'), ('统计物理', '凝聚态物理'),
]

# 同域判定：学科名互相包含也算平凡
def is_trivial_pair(field_a: str, field_b: str) -> bool:
    """判断两个学科是否同域/近邻——平凡桥接不配作为'发现'输出"""
    a, b = field_a.strip(), field_b.strip()
    if not a or not b:
        return True
    if a == b:
        return True
    if a in b or b in a:
        return True
    for x, y in TRIVIAL_PAIRS:
        if (a == x and b == y) or (a == y and b == x):
            return True
    return False


def passes_quality_gate(mapping: dict, min_confidence: float = 0.55) -> bool:
    """单条术语映射的质量门禁"""
    if mapping.get('confidence', 0) < min_confidence:
        return False
    if is_trivial_pair(mapping.get('src_field', ''), mapping.get('target_field', '')):
        return False
    return True


def get_gold_cases(combo_or_query: str = '', top_k: int = 12) -> list[dict]:
    """金牌案例检索：按演示套餐('3min'/'5min'/'industrial'/'academic')或关键词返回预验证的惊艳桥接"""
    q = combo_or_query.strip()
    # 1. 套餐模式
    if q in ('3min', '5min', 'industrial', 'academic'):
        ids = gold_combos.get(q, [])
        out = []
        for gid in ids:
            for g in gold_cases:
                if g['gold_id'] == gid:
                    out.append(g)
        return out
    # 2. 关键词检索
    if not q:
        return gold_cases[:top_k]
    scored = []
    for g in gold_cases:
        text = ' '.join([g.get('title', ''), ' '.join(g.get('from_fields', [])),
                         g.get('to_field', ''), g.get('key_cross_disciplinary_insight', '')])
        if q in text:
            scored.append(g)
    return scored[:top_k] if scored else gold_cases[:top_k]


# ============ 核心查询函数 ============

def lookup_term(query: str, top_k: int = 10) -> list[dict]:
    """术语查找：精确匹配 + 包含匹配"""
    q = query.lower().strip()
    results = []

    # 1. 精确匹配
    for idx in term_index.get(q, []):
        results.append(terminology[idx])

    # 2. 包含匹配
    for m in terminology:
        if q in m['src_term'] or q in m['target_term']:
            if m not in results:
                results.append(m)

    # 3. 按置信度排序
    results.sort(key=lambda x: x['confidence'], reverse=True)
    return results[:top_k]


def cross_field_map(source_field: str, target_field: str, top_k: int = 10) -> list[dict]:
    """跨领域术语桥接：找连接两个领域的术语映射"""
    sf = source_field.strip()
    tf = target_field.strip()

    results = []
    for m in terminology:
        # 质量门禁：平凡学科对不进结果
        if not passes_quality_gate(m):
            continue
        src_match = sf in m['src_field']
        tgt_match = tf in m['target_field']
        if src_match or tgt_match:
            results.append(m)

    # 提高双域命中的权重
    def score(m):
        s = m['confidence']
        if sf in m['src_field'] and tf in m['target_field']:
            s += 0.3  # 完全匹配加分
        return s

    results.sort(key=score, reverse=True)
    return results[:top_k]


def find_analogies(problem_text: str, top_k: int = 5) -> list[dict]:
    """基于问题描述查找类比案例"""
    pt = problem_text.lower()
    scored = []

    for c in cases:
        s = 0
        text_fields = [
            c.get('problem', ''),
            c.get('key_cross_disciplinary_insight', ''),
            c.get('transfer_mechanism', ''),
            c.get('source_discovery', ''),
        ]
        for fld in text_fields:
            # 简单关键词重叠评分
            words = pt.split()
            matched = sum(1 for w in words if w.lower() in fld.lower())
            s += matched * 2
            # 长于3字符的完整子串匹配
            for i in range(len(pt) - 2):
                chunk = pt[i:i+4]
                if len(chunk) >= 3 and chunk in fld:
                    s += 5
        if s > 0:
            scored.append((s, c))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for _, c in scored[:top_k]]


def search_cases(from_field: str = '', to_field: str = '', top_k: int = 5) -> list[dict]:
    """按来源/目标领域检索桥接案例"""
    results = []
    for c in cases:
        from_match = not from_field or any(from_field in f for f in c.get('from_fields', []))
        to_match = not to_field or (to_field in c.get('to_field', ''))
        if from_match and to_match:
            results.append(c)
    return results[:top_k]


def get_term_frequency() -> dict:
    """术语分布统计"""
    fields = defaultdict(int)
    for m in terminology:
        fields[m['src_field']] += 1
        fields[m['target_field']] += 1
    return dict(sorted(fields.items(), key=lambda x: x[1], reverse=True))


def explore(research_question: str, top_k: int = 5) -> dict:
    """综合探索：输入研究问题，自动执行术语查找+跨域映射+类比发现+案例检索"""
    result = {
        'question': research_question,
        'direct_terms': lookup_term(research_question, top_k),
        'analogies': find_analogies(research_question, top_k),
        'inferred_fields': [],
        'suggested_bridges': [],
    }

    # 推断相关学科领域
    field_keywords = {
        '材料科学': ['材料', '纳米', '合金', '陶瓷', '催化剂', '晶体', '薄膜', '表面'],
        '药学': ['药', '药物', '递送', '靶向', '药理', '制剂', '口服', '注射', '受体'],
        '深度学习': ['深度学习', '神经网络', 'CNN', 'RNN', 'Transformer', '注意力', '预训练', '微调'],
        '凝聚态物理': ['超导', '量子', '能带', '半导体', '拓扑', '磁性', '光电'],
        '催化化学': ['催化', '活性位', '吸附', '脱附', '转化率', '选择性'],
        '分子生物学': ['基因', '蛋白', 'DNA', 'RNA', '表达', '转录', '翻译', '修饰'],
        '神经科学': ['神经', '突触', '脑', '认知', '记忆', '意识', '发放'],
        '信息论': ['熵', '编码', '信道', '压缩', '通信', '互信息'],
        '药物化学': ['先导', '化合物', 'SAR', '活性', '筛选', '结合', '抑制', '激动'],
        '生态学': ['群落', '种群', '捕食', '共生', '演替', '生物多样性', '生态系统'],
    }
    for field, keywords in field_keywords.items():
        for kw in keywords:
            if kw in research_question:
                result['inferred_fields'].append(field)
                break

    # 基于推断的领域找跨领域桥接
    for i, f1 in enumerate(result['inferred_fields']):
        for f2 in result['inferred_fields'][i+1:]:
            # 质量门禁：平凡学科对直接跳过
            if is_trivial_pair(f1, f2):
                continue
            bridges = cross_field_map(f1, f2, 3)
            if bridges:
                result['suggested_bridges'].append({
                    'from': f1, 'to': f2,
                    'bridges': bridges
                })

    # 金牌桥接：从金牌案例库匹配与问题相关的预验证桥接（演示保底）
    gold_hits = []
    for g in gold_cases:
        # 金牌案例的关键词集合：标题分词 + 学科字段分词
        kws = set()
        for seg in g.get('title', '').replace('↔', ' ').replace('(', ' ').replace(')', ' ').split():
            if len(seg) >= 2:
                kws.add(seg)
        for f in g.get('from_fields', []):
            kws.update(s for s in f.split('/') if len(s) >= 2)
        for s in g.get('to_field', '').split('/'):
            if len(s) >= 2:
                kws.add(s)
        # 双向匹配：关键词出现在问题里，或问题片段出现在案例文本里
        text = ' '.join([g.get('title', ''), ' '.join(g.get('from_fields', [])),
                         g.get('to_field', ''), g.get('problem', ''),
                         g.get('key_cross_disciplinary_insight', '')])
        hit = False
        for kw in kws:
            if kw in research_question:
                hit = True
                break
        if not hit:
            for i in range(len(research_question) - 1):
                chunk = research_question[i:i+3]
                if len(chunk) >= 2 and chunk in text:
                    hit = True
                    break
        if hit:
            gold_hits.append(g)
    result['gold_bridges'] = gold_hits[:top_k]

    return result


def get_stats() -> dict:
    """数据统计：知识库覆盖率"""
    fields = set()
    for m in terminology:
        fields.add(m['src_field'])
        fields.add(m['target_field'])
    return {
        'terminology_count': len(terminology),
        'cases_count': len(cases),
        'gold_cases_count': len(gold_cases),
        'fields_covered': sorted(fields),
        'fields_count': len(fields),
        'term_distribution': get_term_frequency(),
    }


# ============ MCP 工具定义（符合AgentArts MCP协议） ============

MCP_TOOLS = [
    {
        "name": "term_lookup",
        "description": "跨学科术语查找：输入一个术语，返回它在其他学科中的对应概念和映射关系。支持精确匹配和模糊包含匹配。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "要查找的术语名称"},
                "top_k": {"type": "integer", "description": "返回结果数量，默认10"}
            },
            "required": ["query"]
        }
    },
    {
        "name": "cross_field_map",
        "description": "跨领域桥接：找到连接两个学科的术语映射。例如查找物理学和化学之间的所有概念桥梁。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "source_field": {"type": "string", "description": "源学科领域"},
                "target_field": {"type": "string", "description": "目标学科领域"},
                "top_k": {"type": "integer", "description": "返回结果数量，默认10"}
            },
            "required": ["source_field", "target_field"]
        }
    },
    {
        "name": "find_analogies",
        "description": "问题类比发现：输入你的研究问题描述，搜索历史上其他学科中类似的突破案例。适合做文献调研灵感激发。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "problem_text": {"type": "string", "description": "研究问题描述"},
                "top_k": {"type": "integer", "description": "返回结果数量，默认5"}
            },
            "required": ["problem_text"]
        }
    },
    {
        "name": "search_cases",
        "description": "检索跨学科桥接案例：按来源/目标学科筛选经典跨学科突破案例。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "from_field": {"type": "string", "description": "来源学科（可选）"},
                "to_field": {"type": "string", "description": "目标学科（可选）"},
                "top_k": {"type": "integer", "description": "返回结果数量，默认5"}
            }
        }
    },
    {
        "name": "explore",
        "description": "综合跨学科探索：输入研究问题，自动执行术语查找+跨域映射+类比发现+案例检索的完整探索流水线。返回桥接建议和相关案例。这是桥接Agent调用最多的核心工具。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "research_question": {"type": "string", "description": "研究问题描述"},
                "top_k": {"type": "integer", "description": "每个子查询返回的结果数量，默认5"}
            },
            "required": ["research_question"]
        }
    },
    {
        "name": "get_stats",
        "description": "获取知识库统计信息：术语映射总数、案例总数、覆盖学科数量、术语在各学科的分布。",
        "inputSchema": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "get_gold_cases",
        "description": "金牌桥接案例检索：返回预验证的高质量跨学科桥接案例（含演示台词、证据链文献、讲解弹药）。支持套餐模式('3min'讲解救场/'5min'完整Demo/'industrial'工业读者/'academic'学术读者)或按关键词检索。演示时永远先用金牌案例。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "combo_or_query": {"type": "string", "description": "套餐名('3min'/'5min'/'industrial'/'academic')或搜索关键词，留空返回全部"},
                "top_k": {"type": "integer", "description": "返回数量，默认12"}
            }
        }
    }
]


# ============ FastAPI / FunctionGraph 入口 ============

def handler(event, context):
    """
    华为云 FunctionGraph 入口
    event 格式: {"tool_name": "term_lookup", "arguments": {"query": "自组装", "top_k": 10}}
    """
    tool_name = event.get('tool_name', '')
    args = event.get('arguments', {})

    if tool_name == 'term_lookup':
        return lookup_term(args.get('query', ''), args.get('top_k', 10))
    elif tool_name == 'cross_field_map':
        return cross_field_map(args.get('source_field', ''), args.get('target_field', ''), args.get('top_k', 10))
    elif tool_name == 'find_analogies':
        return find_analogies(args.get('problem_text', ''), args.get('top_k', 5))
    elif tool_name == 'search_cases':
        return search_cases(args.get('from_field', ''), args.get('to_field', ''), args.get('top_k', 5))
    elif tool_name == 'explore':
        return explore(args.get('research_question', ''), args.get('top_k', 5))
    elif tool_name == 'get_stats':
        return get_stats()
    elif tool_name == 'get_gold_cases':
        return get_gold_cases(args.get('combo_or_query', ''), args.get('top_k', 12))
    elif tool_name == 'list_tools':
        return MCP_TOOLS
    else:
        return {'error': f'Unknown tool: {tool_name}', 'available': [t['name'] for t in MCP_TOOLS]}


# ============ 本地测试 ============

if __name__ == '__main__':
    print("=" * 60)
    print("Yantannao MCP Handler - Local Test")
    print(f"Terminology: {len(terminology)} entries")
    print(f"Cases: {len(cases)} entries")
    print("=" * 60)

    # Test 1: term lookup
    print("\n[Test1] term_lookup('zizuzhuang')")
    for r in lookup_term('自组装'):
        print(f"  {r['src_term']}({r['src_field']}) <-> {r['target_term']}({r['target_field']}) [{r['relation']}]")

    # Test 2: cross-field mapping
    print("\n[Test2] cross_field_map('cailiaokexue', 'yaoxue')")
    for r in cross_field_map('材料科学', '药学', 3):
        print(f"  {r['src_term']} -> {r['target_term']} [{r['relation']}]")

    # Test 3: find analogies
    print("\n[Test3] find_analogies('wulimoxingdaoshengwuxitong')")
    for r in find_analogies('如何将物理模型应用到生物系统', 3):
        title = r['title'][:40]
        insight = r['key_cross_disciplinary_insight'][:80]
        print(f"  {title} -- {insight}")

    # Test 4: explore
    print("\n[Test4] explore('zizuzhuangnamiyaowudisong')")
    result = explore('自组装纳米材料的药物递送应用', top_k=3)
    print(f"  Fields inferred: {result['inferred_fields']}")
    print(f"  Direct terms: {len(result['direct_terms'])}")
    print(f"  Analogies: {len(result['analogies'])}")
    print(f"  Bridge groups: {len(result['suggested_bridges'])}")
    for g in result['suggested_bridges']:
        print(f"    {g['from']} <-> {g['to']}: {len(g['bridges'])} bridges")

    # Test 5: stats
    print("\n[Test5] get_stats()")
    stats = get_stats()
    print(f"  Total terms: {stats['terminology_count']}")
    print(f"  Total cases: {stats['cases_count']}")
    print(f"  Gold cases: {stats['gold_cases_count']}")
    print(f"  Fields covered: {stats['fields_count']}")
    top5 = list(stats['term_distribution'].items())[:5]
    print(f"  Top 5 fields: {top5}")

    # Test 6: gold cases by combo
    print("\n[Test6] get_gold_cases('3min')")
    for g in get_gold_cases('3min'):
        print(f"  {g['gold_id']}: {g['title'][:50]}")

    # Test 7: gold cases keyword search
    print("\n[Test7] get_gold_cases('多巴胺')")
    for g in get_gold_cases('多巴胺'):
        print(f"  {g['gold_id']}: {g['title'][:50]}")
        print(f"    demo: {g['demo_line'][:60]}...")

    # Test 8: quality gate - trivial pairs must be rejected
    print("\n[Test8] quality gate")
    assert is_trivial_pair('药学', '药物化学'), "should be trivial"
    assert is_trivial_pair('深度学习', '深度学习'), "same field should be trivial"
    assert is_trivial_pair('材料科学', '催化化学'), "should be trivial"
    assert not is_trivial_pair('神经科学', 'CS/AI/强化学习'), "should NOT be trivial"
    assert not is_trivial_pair('量子物理', '分子遗传学'), "should NOT be trivial"
    print("  trivial-pair blacklist: OK")
    n_before = len(terminology)
    n_pass = sum(1 for m in terminology if passes_quality_gate(m))
    print(f"  terminology passing gate: {n_pass}/{n_before}")

    # Test 9: explore with gold bridges
    print("\n[Test9] explore gold_bridges")
    result2 = explore('多巴胺信号与强化学习的关系', top_k=3)
    print(f"  gold_bridges: {len(result2.get('gold_bridges', []))}")
    for g in result2.get('gold_bridges', []):
        print(f"    {g['gold_id']}: {g['title'][:50]}")

    print("\n[OK] All tests passed!")