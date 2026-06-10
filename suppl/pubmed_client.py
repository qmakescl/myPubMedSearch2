import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Optional
import requests

ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
ESUMMARY_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
DEFAULT_TOOL_NAME = "suppl_pubmed_search"


def search_pubmed(
    query: str,
    retmax: int = 10,
    sort: str = "relevance",
    email: Optional[str] = None,
    api_key: Optional[str] = None,
) -> List[str]:
    """PubMed에서 검색 쿼리에 매칭되는 PMID 목록을 반환합니다.

    Args:
        query: 검색 키워드
        retmax: 최대 결과 개수
        sort: 정렬 방식 ('relevance' 또는 'pub_date')
        email: NCBI 정책용 이메일 (선택)
        api_key: NCBI API Key (선택)
    """
    if not query.strip():
        return []

    params: Dict[str, Any] = {
        "db": "pubmed",
        "term": query,
        "retmax": retmax,
        "retmode": "json",
        "tool": DEFAULT_TOOL_NAME,
    }

    if sort == "pub_date":
        params["sort"] = "pub_date"
    else:
        params["sort"] = "relevance"

    if email:
        params["email"] = email
    if api_key:
        params["api_key"] = api_key

    try:
        response = requests.get(ESEARCH_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        return data.get("esearchresult", {}).get("idlist", [])
    except Exception as e:
        print(f"Error searching PubMed: {e}")
        return []


def parse_efetch_abstracts(xml_data: str) -> Dict[str, str]:
    """efetch XML 응답에서 PMID별 초록(Abstract) 텍스트를 추출합니다."""
    abstracts: Dict[str, str] = {}
    if not xml_data:
        return abstracts

    try:
        root = ET.fromstring(xml_data)
        for article in root.findall(".//PubmedArticle"):
            pmid_el = article.find(".//MedlineCitation/PMID")
            if pmid_el is None or pmid_el.text is None:
                continue
            pmid = pmid_el.text.strip()

            abstract_texts = article.findall(".//Article/Abstract/AbstractText")
            if abstract_texts:
                parts = []
                for text_el in abstract_texts:
                    label = text_el.get("Label")
                    text_content = "".join(text_el.itertext()).strip()
                    if label:
                        parts.append(f"**{label}**: {text_content}")
                    else:
                        parts.append(text_content)
                abstracts[pmid] = "\n\n".join(parts)
            else:
                abstracts[pmid] = "No abstract available."
    except Exception as e:
        print(f"Error parsing efetch XML: {e}")
    return abstracts


def fetch_details(
    pmids: List[str], email: Optional[str] = None, api_key: Optional[str] = None
) -> List[Dict[str, Any]]:
    """PMID 목록을 기반으로 논문 상세 정보를 가져옵니다.

    esummary (기본 정보)와 efetch (초록 정보) 결과를 결합합니다.
    """
    if not pmids:
        return []

    id_str = ",".join(pmids)

    # 1. esummary로 기본 메타데이터 로드
    summary_params: Dict[str, Any] = {
        "db": "pubmed",
        "id": id_str,
        "retmode": "json",
        "tool": DEFAULT_TOOL_NAME,
    }
    if email:
        summary_params["email"] = email
    if api_key:
        summary_params["api_key"] = api_key

    summaries = {}
    try:
        response = requests.get(ESUMMARY_URL, params=summary_params, timeout=15)
        response.raise_for_status()
        data = response.json()
        summaries = data.get("result", {})
    except Exception as e:
        print(f"Error fetching summaries: {e}")

    # 2. efetch로 초록(Abstract) XML 로드
    fetch_params: Dict[str, Any] = {
        "db": "pubmed",
        "id": id_str,
        "retmode": "xml",
        "tool": DEFAULT_TOOL_NAME,
    }
    if email:
        fetch_params["email"] = email
    if api_key:
        fetch_params["api_key"] = api_key

    abstracts = {}
    try:
        response = requests.get(EFETCH_URL, params=fetch_params, timeout=20)
        response.raise_for_status()
        abstracts = parse_efetch_abstracts(response.text)
    except Exception as e:
        print(f"Error fetching abstracts XML: {e}")

    # 3. 데이터 결합
    results = []
    for pmid in pmids:
        doc = summaries.get(pmid, {})
        if not doc:
            continue

        title = doc.get("title", "No Title")
        pub_date = doc.get("pubdate", "Unknown Date")
        journal = doc.get("source", "Unknown Journal")

        # 저자 파싱
        author_list = doc.get("authors", [])
        authors = ", ".join([a["name"] for a in author_list if "name" in a])
        if not authors:
            authors = "Unknown Authors"

        # DOI 찾기
        doi = ""
        for article_id in doc.get("articleids", []):
            if article_id.get("idtype") == "doi":
                doi = article_id.get("value", "")
                break

        # 초록 결합
        abstract = abstracts.get(pmid, "No abstract available.")

        results.append(
            {
                "pmid": pmid,
                "title": title,
                "authors": authors,
                "journal": journal,
                "pub_date": pub_date,
                "doi": doi,
                "abstract": abstract,
                "pubmed_url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                "doi_url": f"https://doi.org/{doi}" if doi else "",
            }
        )

    return results
