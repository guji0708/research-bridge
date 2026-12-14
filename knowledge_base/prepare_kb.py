#!/usr/bin/env python3
"""
将知识库的JSONL/JSON文件转换为AgentArts知识库可上传的纯文本格式。
AgentArts知识库支持.txt/.docx/.pdf等文本文件，按段落自动分块。
输出3个文件到 knowledge_base/agentarts_ready/ 目录。
"""
import json, os

KB_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(KB_DIR, 'agentarts_ready')
os.makedirs(OUT_DIR, exist_ok=True)

def load_jsonl(path):
    items = []
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items

def load_json(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

# ============ 1. 术语映射表 → 单个txt ============
term_dir = os.path.join(KB_DIR, '术语映射表')
all_terms = []
if os.path.isdir(term_dir):
    for fname in sorted(os.listdir(term_dir)):
        if fname.endswith('.jsonl'):
            all_terms.extend(load_jsonl(os.path.join(term_dir, fname)))

with open(os.path.join(OUT_DIR, 'kb_术语跨学科映射表.txt'), 'w', encoding='utf-8') as f:
    f.write('# 术语跨学科映射表\n')
    f.write(f'# 共 {len(all_terms)} 条映射，覆盖材料科学/药学/深度学习/凝聚态物理/催化化学/分子生物学/神经科学等学科\n')
    f.write('# 每条映射记录：源学科术语 与 目标学科术语 之间的对应关系\n\n')
    for i, m in enumerate(all_terms, 1):
        f.write(f'--- 映射 {i:03d} ---\n')
        f.write(f'源术语：{m.get("src_term", "")}\n')
        f.write(f'源学科：{m.get("src_field", "")}\n')
        f.write(f'目标术语：{m.get("target_term", "")}\n')
        f.write(f'目标学科：{m.get("target_field", "")}\n')
        f.write(f'关系类型：{m.get("relation", "")}\n')
        f.write(f'置信度：{m.get("confidence", 0)}\n')
        f.write(f'解释说明：{m.get("explanation", m.get("expl", ""))}\n\n')
print(f'术语映射表: {len(all_terms)} 条 → kb_术语跨学科映射表.txt')

# ============ 2. 桥接案例库 → 单个txt ============
case_dir = os.path.join(KB_DIR, '桥接案例库')
all_cases = []
if os.path.isdir(case_dir):
    for fname in sorted(os.listdir(case_dir)):
        if fname.endswith('.json'):
            all_cases.append(load_json(os.path.join(case_dir, fname)))

with open(os.path.join(OUT_DIR, 'kb_桥接案例库.txt'), 'w', encoding='utf-8') as f:
    f.write('# 跨学科桥接案例库\n')
    f.write(f'# 共 {len(all_cases)} 个经典跨学科突破案例\n')
    f.write('# 每个案例记录：历史上一次成功的跨学科知识迁移，包含问题、发现、迁移机制和验证证据\n\n')
    for i, c in enumerate(all_cases, 1):
        f.write(f'=== 案例 {i:03d} ===\n')
        f.write(f'标题：{c.get("title", "")}\n')
        f.write(f'年份：{c.get("year", "")}\n')
        f.write(f'来源学科：{", ".join(c.get("from_fields", []))}\n')
        f.write(f'目标学科：{c.get("to_field", "")}\n')
        f.write(f'核心问题：{c.get("problem", "")}\n')
        f.write(f'来源发现：{c.get("source_discovery", "")}\n')
        f.write(f'迁移机制：{c.get("transfer_mechanism", "")}\n')
        f.write(f'跨学科洞察：{c.get("key_cross_disciplinary_insight", "")}\n')
        f.write(f'验证证据：{c.get("verification_evidence", "")}\n')
        f.write(f'影响：{c.get("impact", "")}\n')
        f.write(f'桥接类型：{c.get("cross_discipline_type", "")}\n\n')
print(f'桥接案例库: {len(all_cases)} 个 → kb_桥接案例库.txt')

# ============ 3. 金牌案例库 → 单个txt ============
gold_path = os.path.join(KB_DIR, 'gold_cases.json')
gold_data = load_json(gold_path) if os.path.isfile(gold_path) else {'cases': []}
gold_cases = gold_data.get('cases', [])

with open(os.path.join(OUT_DIR, 'kb_金牌桥接案例库.txt'), 'w', encoding='utf-8') as f:
    f.write('# 金牌桥接案例库（预验证·演示保底）\n')
    f.write(f'# 共 {len(gold_cases)} 个预验证金牌桥接案例\n')
    f.write('# 入选标准：机制同构可证明 + 文献可查证 + 30秒讲明白\n')
    f.write('# 这些案例用于：①演示保底 ②桥接Agent的few-shot范例 ③讲解弹药\n\n')
    for g in gold_cases:
        f.write(f'★ {g.get("gold_id", "")} {g.get("title", "")} ★\n')
        f.write(f'年份：{g.get("year", "")}\n')
        f.write(f'来源学科：{", ".join(g.get("from_fields", []))}\n')
        f.write(f'目标学科：{g.get("to_field", "")}\n')
        f.write(f'核心问题：{g.get("problem", "")}\n')
        f.write(f'来源发现：{g.get("source_discovery", "")}\n')
        f.write(f'迁移机制：{g.get("transfer_mechanism", "")}\n')
        f.write(f'跨学科洞察：{g.get("key_cross_disciplinary_insight", "")}\n')
        f.write(f'验证证据：{g.get("verification_evidence", "")}\n')
        f.write(f'置信度：{g.get("confidence", 0)}\n')
        f.write(f'30秒演示台词：{g.get("demo_line", "")}\n')
        f.write(f'影响：{g.get("impact", "")}\n')
        f.write(f'桥接类型：{g.get("cross_discipline_type", "")}\n')
        if g.get('honesty_note'):
            f.write(f'诚实标注：{g["honesty_note"]}\n')
        f.write('\n')
print(f'金牌案例库: {len(gold_cases)} 个 → kb_金牌桥接案例库.txt')

print(f'\n输出目录: {OUT_DIR}')
for fname in sorted(os.listdir(OUT_DIR)):
    size = os.path.getsize(os.path.join(OUT_DIR, fname))
    print(f'  {fname}  ({size/1024:.1f}KB)')
