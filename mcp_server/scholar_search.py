#!/usr/bin/env python3
"""
研探号 — Academic Search MCP Connector
==========================================
提供 arXiv、Semantic Scholar、PubMed 三个学术搜索引擎的统一 MCP 接口，
全部使用免费公开 API，无需注册 API Key。

工具列表:
  search_arxiv(query, max_results=10)          — arXiv 论文搜索
  search_semantic_scholar(query, max_results=10) — Semantic Scholar 论文搜索
  search_pubmed(query, max_results=10)         — PubMed 生物医学搜索
  cross_discipline_search(concept_a, field_a, concept_b, field_b) — 跨学科联合搜索
  get_paper_abstract(paper_id, source)          — 获取论文摘要
  find_bridge_papers(field_a, field_b, max_results=15) — 发现两领域间的桥接论文

API 限制（无 Key 情况）:
  - arXiv: 无限制（公共 API，建议 1 req/s 礼貌访问）
  - Semantic Scholar: 100 req / 5 min。无 Key 易触发 429，内置自动重试+退避
  - PubMed: 3 req/s (无 Key), 10 req/s (有 Key)

用法:
  python scholar_search.py                    # 运行交互式测试
  python scholar_search.py --tool <name> --args '<json>'  # 命令行调用
"""

import urllib.request
import urllib.parse
import urllib.error
import json
import xml.etree.ElementTree as ET
import time
import sys
import re
from typing import Optional

# ============================================================
# Rate limiter
# ============================================================
_last_request_time = {}

def _rate_limit(source: str, min_interval: float):
    """Simple rate limiter to be polite to APIs."""
    now = time.time()
    if source in _last_request_time:
        elapsed = now - _last_request_time[source]
        if elapsed < min_interval:
            time.sleep(min_interval - elapsed)
    _last_request_time[source] = time.time()


# ============================================================
# arXiv connector
# ============================================================
ARXIV_API = "https://export.arxiv.org/api/query"

def search_arxiv(query: str, max_results: int = 10) -> dict:
    """
    Search arXiv for papers matching the query.

    Args:
        query: Search query (supports AND/OR, field:value syntax)
        max_results: Max papers to return (default 10, max 100)

    Returns:
        dict with 'total_hits', 'papers' list of {title, authors, summary, published, url, arxiv_id, category}
    """
    _rate_limit("arxiv", 1.0)
    max_results = min(max_results, 100)

    params = urllib.parse.urlencode({
        "search_query": query,
        "start": 0,
        "max_results": max_results,
        "sortBy": "relevance",
        "sortOrder": "descending",
    })
    url = f"{ARXIV_API}?{params}"

    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Yantannao/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            xml_data = resp.read().decode("utf-8")
    except urllib.error.URLError as e:
        return {"error": f"arXiv API error: {e}", "papers": [], "total_hits": 0}

    # Parse Atom XML
    ns = {
        "atom": "http://www.w3.org/2005/Atom",
        "arxiv": "http://arxiv.org/schemas/atom",
        "opensearch": "http://a9.com/-/spec/opensearch/1.1/",
    }
    root = ET.fromstring(xml_data)
    total = root.findtext("opensearch:totalResults", "0", ns)
    papers = []
    for entry in root.findall("atom:entry", ns):
        title = entry.findtext("atom:title", "", ns).strip().replace("\n", " ")
        summary = entry.findtext("atom:summary", "", ns).strip().replace("\n", " ")
        published = entry.findtext("atom:published", "", ns)
        arxiv_id = entry.findtext("atom:id", "", ns).split("/abs/")[-1]
        category = entry.find("arxiv:primary_category", ns)
        cat_name = category.get("term", "") if category is not None else ""
        authors = [
            a.findtext("atom:name", "", ns)
            for a in entry.findall("atom:author", ns)
        ]
        papers.append({
            "arxiv_id": arxiv_id,
            "title": title,
            "authors": authors[:10],
            "summary": summary[:600],
            "published": published[:10] if published else "",
            "category": cat_name,
            "url": f"https://arxiv.org/abs/{arxiv_id}",
        })

    return {"total_hits": int(total), "papers": papers, "source": "arxiv"}


# ============================================================
# Semantic Scholar connector
# ============================================================
S2_BASE = "https://api.semanticscholar.org/graph/v1"

def search_semantic_scholar(
    query: str, max_results: int = 10, fields_of_study: str = ""
) -> dict:
    """
    Search Semantic Scholar for papers.

    Args:
        query: Search query
        max_results: Max papers (default 10, max 100)
        fields_of_study: Optional comma-separated field filter (e.g. "Computer Science,Medicine")

    Returns:
        dict with 'total_hits', 'papers' list of {paperId, title, authors, abstract, year, venue, fieldsOfStudy, url, citationCount}
    """
    _rate_limit("s2", 3.0)  # ~20/min, well under 100/5min limit
    max_results = min(max_results, 100)

    params = {
        "query": query,
        "limit": max_results,
        "fields": "paperId,title,abstract,year,authors,venue,fieldsOfStudy,citationCount,url",
    }
    url = f"{S2_BASE}/paper/search?{urllib.parse.urlencode(params)}"

    # Retry with exponential backoff for 429 rate limiting
    data = None
    last_error = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Yantannao/1.0 (mailto:student@example.com)"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as e:
            last_error = e
            if e.code == 429 and attempt < 3:
                wait = (2 ** attempt) * 2
                time.sleep(wait)
                continue
            if attempt == 3:
                # Last resort: try the recommended endpoint
                try:
                    alt_url = f"{S2_BASE}/paper/search?{urllib.parse.urlencode(params)}&offset=0"
                    req2 = urllib.request.Request(alt_url, headers={"User-Agent": "Yantannao/1.0"})
                    with urllib.request.urlopen(req2, timeout=30) as resp2:
                        data = json.loads(resp2.read().decode("utf-8"))
                    break
                except Exception:
                    pass
        except urllib.error.URLError as e:
            last_error = e
            if attempt < 3:
                time.sleep(2)
                continue
    if data is None:
        return {"error": f"Semantic Scholar API error (retries exhausted): {last_error}", "papers": [], "total_hits": 0}

    papers = []
    for p in data.get("data", []):
        authors_list = [a.get("name", "") for a in p.get("authors", [])[:8]]
        fields = p.get("fieldsOfStudy", []) or []
        abstract = p.get("abstract", "") or ""
        # Apply field filter if specified
        if fields_of_study:
            filter_fields = [f.strip().lower() for f in fields_of_study.split(",")]
            field_lower = [f.lower() for f in fields]
            if not any(ff in fl for ff in filter_fields for fl in field_lower):
                continue
        papers.append({
            "paperId": p.get("paperId", ""),
            "title": p.get("title", ""),
            "authors": authors_list,
            "abstract": abstract[:600],
            "year": p.get("year"),
            "venue": p.get("venue", ""),
            "fieldsOfStudy": fields,
            "citationCount": p.get("citationCount", 0),
            "url": p.get("url", ""),
        })

    return {"total_hits": data.get("total", 0), "papers": papers, "source": "semantic_scholar"}


# ============================================================
# PubMed connector
# ============================================================
PUBMED_BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"

def search_pubmed(query: str, max_results: int = 10) -> dict:
    """
    Search PubMed for biomedical papers.

    Args:
        query: Search query (supports PubMed query syntax including MeSH terms)
        max_results: Max papers (default 10, max 50)

    Returns:
        dict with 'total_hits', 'papers' list of {pmid, title, authors, abstract, journal, year, doi, url}
    """
    _rate_limit("pubmed", 0.35)
    max_results = min(max_results, 50)

    # Step 1: Search for PMIDs
    search_params = urllib.parse.urlencode({
        "db": "pubmed",
        "term": query,
        "retmax": max_results,
        "retmode": "json",
        "sort": "relevance",
    })
    search_url = f"{PUBMED_BASE}/esearch.fcgi?{search_params}"

    try:
        req = urllib.request.Request(search_url, headers={"User-Agent": "Yantannao/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            search_data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as e:
        return {"error": f"PubMed search error: {e}", "papers": [], "total_hits": 0}

    pmids = search_data.get("esearchresult", {}).get("idlist", [])
    total = int(search_data.get("esearchresult", {}).get("count", "0"))

    if not pmids:
        return {"total_hits": total, "papers": [], "source": "pubmed"}

    # Step 2: Fetch abstracts for PMIDs
    _rate_limit("pubmed", 0.35)
    fetch_params = urllib.parse.urlencode({
        "db": "pubmed",
        "id": ",".join(pmids),
        "rettype": "abstract",
        "retmode": "xml",
    })
    fetch_url = f"{PUBMED_BASE}/efetch.fcgi?{fetch_params}"

    try:
        req = urllib.request.Request(fetch_url, headers={"User-Agent": "Yantannao/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            xml_data = resp.read().decode("utf-8")
    except urllib.error.URLError as e:
        return {"error": f"PubMed fetch error: {e}", "papers": [], "total_hits": total}

    # Parse XML
    papers = []
    root = ET.fromstring(xml_data)
    for article in root.findall(".//PubmedArticle"):
        pmid = article.findtext(".//PMID", "")
        title = article.findtext(".//ArticleTitle", "")
        abstract = article.findtext(".//Abstract/AbstractText", "")
        if not abstract:
            parts = article.findall(".//Abstract/AbstractText")
            abstract = " ".join(p.text or "" for p in parts)
        journal = article.findtext(".//Journal/Title", "")

        # Authors
        authors = []
        for au in article.findall(".//Author"):
            last = au.findtext("LastName", "")
            fore = au.findtext("ForeName", "")
            if last:
                authors.append(f"{last} {fore}".strip())

        # Year
        year = article.findtext(".//PubDate/Year", "") or article.findtext(".//ArticleDate/Year", "")

        # DOI
        doi = ""
        for eid in article.findall(".//ELocationID"):
            if eid.get("EIdType") == "doi":
                doi = (eid.text or "").strip()

        papers.append({
            "pmid": pmid,
            "title": (title or "").strip(),
            "authors": authors[:10],
            "abstract": (abstract or "").strip()[:600],
            "journal": (journal or "").strip(),
            "year": year,
            "doi": doi,
            "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
        })

    return {"total_hits": total, "papers": papers, "source": "pubmed"}


# ============================================================
# Cross-discipline search (the core innovation)
# ============================================================
def cross_discipline_search(
    concept_a: str, field_a: str,
    concept_b: str, field_b: str,
    max_per_source: int = 5
) -> dict:
    """
    Search for papers at the intersection of two disciplines.
    This is the KEY tool for the bridge discovery pipeline.

    Strategy:
      1. Search both concepts on arXiv (preprint bridge papers)
      2. Search the combined query on Semantic Scholar (published cross-disciplinary papers)
      3. Return deduplicated, relevance-sorted results with bridge annotations

    Args:
        concept_a, concept_b: Two concepts from different fields
        field_a, field_b: The source fields of the concepts
        max_per_source: Max papers per engine

    Returns:
        dict with bridge suggestions and papers from each source
    """
    results = {"concept_pair": [concept_a, concept_b], "field_pair": [field_a, field_b]}

    # arXiv: search both ways
    arxiv_a = search_arxiv(f"{concept_a} AND {concept_b}", max_per_source)
    arxiv_b = search_arxiv(f"({concept_a}) AND ({field_b})", max_per_source)
    results["arxiv"] = arxiv_a["papers"][:max_per_source]

    # Semantic Scholar: broader interdisciplinary search
    s2_query = f"{concept_a} {concept_b}"
    s2_results = search_semantic_scholar(s2_query, max_per_source * 2)
    # Filter for papers that span both fields
    bridge_papers = []
    for p in s2_results["papers"]:
        fos = [f.lower() for f in p.get("fieldsOfStudy", [])]
        has_a = field_a.lower() in " ".join(fos)
        has_b = field_b.lower() in " ".join(fos)
        if has_a or has_b:
            p["bridge_relevance"] = "high" if (has_a and has_b) else "medium"
            bridge_papers.append(p)
    results["semantic_scholar"] = bridge_papers[:max_per_source]

    # PubMed: only if one field is biomedical
    if any(f.lower() in ("biology", "medicine", "pharmacy", "neuroscience",
                          "biochemistry", "immunology", "genetics")
           for f in [field_a.lower(), field_b.lower()]):
        pubmed_q = f"({concept_a}[Title/Abstract]) AND ({concept_b}[Title/Abstract])"
        pubmed_results = search_pubmed(pubmed_q, max_per_source)
        results["pubmed"] = pubmed_results["papers"][:max_per_source]
    else:
        results["pubmed"] = []

    # Merge and deduplicate by title similarity
    all_papers = (results["arxiv"] + results["semantic_scholar"] + results["pubmed"])
    seen_titles = set()
    merged = []
    for p in all_papers:
        title_key = p.get("title", "")[:60].lower()
        if title_key not in seen_titles:
            seen_titles.add(title_key)
            merged.append(p)

    results["merged_count"] = len(merged)
    results["bridge_suggestion"] = (
        f"Found {len(merged)} papers potentially bridging {field_a} ({concept_a}) "
        f"and {field_b} ({concept_b}). "
        f"Key observation: papers at this intersection may offer transferable methods, "
        f"shared mathematical structures, or analogous phenomena across disciplines."
    )

    return results


def get_paper_abstract(paper_id: str, source: str = "arxiv") -> dict:
    """
    Fetch full abstract for a specific paper by ID.

    Args:
        paper_id: arXiv ID, Semantic Scholar paperId, or PubMed PMID
        source: "arxiv", "semantic_scholar", or "pubmed"

    Returns:
        dict with paper details
    """
    if source == "arxiv":
        results = search_arxiv(f"id:{paper_id}", 1)
        return results["papers"][0] if results["papers"] else {"error": "Not found"}
    elif source == "semantic_scholar":
        url = f"{S2_BASE}/paper/{paper_id}?fields=paperId,title,abstract,year,authors,venue,fieldsOfStudy,citationCount,url"
        _rate_limit("s2", 3.0)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Yantannao/1.0"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            return {"error": str(e)}
    elif source == "pubmed":
        results = search_pubmed(f"{paper_id}[uid]", 1)
        return results["papers"][0] if results["papers"] else {"error": "Not found"}
    else:
        return {"error": f"Unknown source: {source}"}


def find_bridge_papers(
    field_a: str, field_b: str, max_results: int = 15
) -> dict:
    """
    Discover papers that bridge two academic fields.
    Uses a smart query strategy to find papers that cite or connect both fields.

    Query strategies:
      1. Direct intersection: "{field_a} {field_b}" on Semantic Scholar
      2. Method transfer: "applying {field_a} to {field_b}" on arXiv
      3. Analogy search: "{field_a} inspired by {field_b}" on Semantic Scholar

    Args:
        field_a, field_b: Two field names (e.g. "machine learning", "drug discovery")
        max_results: Max papers to return

    Returns:
        dict with bridge papers and query strategy descriptions
    """
    queries = [
        (f"{field_a} {field_b}", "direct_intersection"),
        (f"applying {field_a} to {field_b}", "method_transfer"),
        (f"{field_a} for {field_b}", "application"),
    ]
    all_papers = []
    for q, strategy in queries:
        try:
            s2r = search_semantic_scholar(q, max_results // 3)
            for p in s2r["papers"]:
                p["query_strategy"] = strategy
            all_papers.extend(s2r["papers"])
        except Exception:
            pass
        _rate_limit("s2", 1.0)  # extra spacing between calls

    # Also try arXiv
    try:
        ar = search_arxiv(f"({field_a}) AND ({field_b})", max_results // 2)
        for p in ar["papers"]:
            p["query_strategy"] = "direct_intersection_arxiv"
        all_papers.extend(ar["papers"])
    except Exception:
        pass

    # Deduplicate
    seen = set()
    unique = []
    for p in all_papers:
        t = p.get("title", "")[:80].lower()
        if t not in seen:
            seen.add(t)
            p["_bridge_score"] = _score_bridge(p, field_a, field_b)
            unique.append(p)

    # Sort by bridge score
    unique.sort(key=lambda x: x.get("_bridge_score", 0), reverse=True)

    return {
        "field_pair": [field_a, field_b],
        "total_found": len(unique),
        "query_strategies": [q[1] for q in queries],
        "bridge_papers": unique[:max_results],
    }


def _score_bridge(paper: dict, field_a: str, field_b: str) -> float:
    """Score how well a paper bridges two fields (higher = better bridge)."""
    score = 0.0
    text = f"{paper.get('title', '')} {paper.get('abstract', '')}".lower()
    fa, fb = field_a.lower(), field_b.lower()

    if fa in text:
        score += 3
    if fb in text:
        score += 3
    if fa in text and fb in text:
        score += 5  # bonus for mentioning both

    # Title mentions both = strong bridge
    title_lower = paper.get("title", "").lower()
    if fa in title_lower and fb in title_lower:
        score += 4

    # Citation bonus
    score += min(paper.get("citationCount", 0) / 50, 5)

    # Bridge keywords in abstract
    bridge_words = ["bridge", "interdisciplinary", "cross-disciplinary",
                    "transfer", "apply", "inspire", "analogy", "unify"]
    abstract = paper.get("abstract", "").lower()
    score += sum(1 for w in bridge_words if w in abstract)

    return score


# ============================================================
# MCP-style JSON tool dispatch
# ============================================================
TOOLS = {
    "search_arxiv": search_arxiv,
    "search_semantic_scholar": search_semantic_scholar,
    "search_pubmed": search_pubmed,
    "cross_discipline_search": cross_discipline_search,
    "get_paper_abstract": get_paper_abstract,
    "find_bridge_papers": find_bridge_papers,
}


def mcp_call(tool: str, args: dict) -> dict:
    """MCP-style tool call dispatcher."""
    if tool not in TOOLS:
        return {"error": f"Unknown tool: {tool}. Available: {list(TOOLS.keys())}"}
    try:
        return TOOLS[tool](**args)
    except Exception as e:
        return {"error": f"Tool '{tool}' failed: {type(e).__name__}: {e}"}


# ============================================================
# CLI / Testing
# ============================================================
if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == '--tool':
        tool_name = sys.argv[2]
        args = json.loads(sys.argv[3]) if len(sys.argv) >= 4 else {}
        result = mcp_call(tool_name, args)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("=" * 60)
        print("Scholar Search MCP — Interactive Test")
        print("APIs: arXiv / Semantic Scholar / PubMed (all free, no key)")
        print("=" * 60)

        tests = []

        # Test 1: arXiv search
        print("\n[Test1] search_arxiv: 'graph neural network drug discovery'")
        r1 = search_arxiv("graph neural network drug discovery", 3)
        print(f"  Found {r1['total_hits']} papers on arXiv")
        for p in r1["papers"]:
            print(f"  - {p['title'][:80]}")
        tests.append(("arXiv search", r1["total_hits"] > 0))

        # Test 2: Semantic Scholar
        print("\n[Test2] search_semantic_scholar: 'physics inspired neural network'")
        r2 = search_semantic_scholar("physics inspired neural network", 3)
        print(f"  Found {r2['total_hits']} papers on Semantic Scholar")
        for p in r2["papers"]:
            print(f"  - {p['title'][:80]}")
        tests.append(("Semantic Scholar search", r2["total_hits"] > 0))

        # Test 3: PubMed
        print("\n[Test3] search_pubmed: 'machine learning cancer diagnosis'")
        r3 = search_pubmed("machine learning cancer diagnosis", 3)
        print(f"  Found {r3['total_hits']} papers on PubMed")
        for p in r3["papers"]:
            print(f"  - {p['title'][:80]}")
        tests.append(("PubMed search", r3["total_hits"] > 0))

        # Test 4: Cross-discipline search (the core tool)
        print("\n[Test4] cross_discipline_search: material_science:self_assembly x pharmacy:drug_delivery")
        r4 = cross_discipline_search(
            "self assembly", "materials science",
            "drug delivery", "pharmacy", max_per_source=3
        )
        print(f"  Merged: {r4['merged_count']} unique bridge papers")
        print(f"  arXiv: {len(r4.get('arxiv', []))}, S2: {len(r4.get('semantic_scholar', []))}, PubMed: {len(r4.get('pubmed', []))}")
        print(f"  Suggestion: {r4['bridge_suggestion'][:120]}")
        tests.append(("Cross-discipline search", r4["merged_count"] > 0))

        # Test 5: Find bridge papers
        print("\n[Test5] find_bridge_papers: 'reinforcement learning' x 'neuroscience'")
        r5 = find_bridge_papers("reinforcement learning", "neuroscience", 5)
        print(f"  Found {r5['total_found']} potential bridge papers")
        for p in r5["bridge_papers"][:3]:
            score = p.get("_bridge_score", 0)
            print(f"  [{score:.1f}] {p['title'][:70]}")
        tests.append(("Find bridge papers", r5["total_found"] > 0))

        # Summary
        print("\n" + "=" * 60)
        passed = sum(1 for _, ok in tests if ok)
        print(f"Results: {passed}/{len(tests)} tests passed")
        for name, ok in tests:
            print(f"  {'[OK]' if ok else '[FAIL]'} {name}")
        print("=" * 60)