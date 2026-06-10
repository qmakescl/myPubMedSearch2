from unittest.mock import MagicMock, patch
import pytest
from suppl.pubmed_client import (
    fetch_details,
    parse_efetch_abstracts,
    search_pubmed,
)


@patch("suppl.pubmed_client.requests.get")
def test_search_pubmed_success(mock_get):
    # Mocking esearch response
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "esearchresult": {"idlist": ["12345", "67890"]}
    }
    mock_get.return_value = mock_response

    results = search_pubmed("cancer", retmax=5, sort="relevance")

    assert results == ["12345", "67890"]
    mock_get.assert_called_once()
    args, kwargs = mock_get.call_args
    assert "term" in kwargs["params"]
    assert kwargs["params"]["term"] == "cancer"
    assert kwargs["params"]["retmax"] == 5
    assert kwargs["params"]["sort"] == "relevance"


@patch("suppl.pubmed_client.requests.get")
def test_search_pubmed_empty_or_error(mock_get):
    # Mocking empty search result
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"esearchresult": {"idlist": []}}
    mock_get.return_value = mock_response

    results = search_pubmed("nonexistent_term")
    assert results == []

    # Mocking error
    mock_get.side_effect = Exception("Connection error")
    results_err = search_pubmed("error")
    assert results_err == []


def test_parse_efetch_abstracts():
    xml_data = """<?xml version="1.0" encoding="utf-8"?>
    <PubmedArticleSet>
        <PubmedArticle>
            <MedlineCitation>
                <PMID>12345</PMID>
            </MedlineCitation>
            <Article>
                <Abstract>
                    <AbstractText Label="BACKGROUND">Background details here.</AbstractText>
                    <AbstractText Label="METHODS">Methodology described.</AbstractText>
                    <AbstractText>Conclusion text.</AbstractText>
                </Abstract>
            </Article>
        </PubmedArticle>
        <PubmedArticle>
            <MedlineCitation>
                <PMID>67890</PMID>
            </MedlineCitation>
            <Article>
                <Abstract>
                    <AbstractText>Simple single paragraph abstract.</AbstractText>
                </Abstract>
            </Article>
        </PubmedArticle>
    </PubmedArticleSet>
    """
    abstracts = parse_efetch_abstracts(xml_data)

    assert "12345" in abstracts
    assert "67890" in abstracts

    assert "**BACKGROUND**: Background details here." in abstracts["12345"]
    assert "**METHODS**: Methodology described." in abstracts["12345"]
    assert "Conclusion text." in abstracts["12345"]
    assert abstracts["67890"] == "Simple single paragraph abstract."


@patch("suppl.pubmed_client.requests.get")
def test_fetch_details_success(mock_get):
    # Mocking 두 개의 get 호출 (첫 번째: esummary, 두 번째: efetch)
    mock_summary_resp = MagicMock()
    mock_summary_resp.status_code = 200
    mock_summary_resp.json.return_value = {
        "result": {
            "uids": ["12345"],
            "12345": {
                "title": "A Great Scientific Paper",
                "pubdate": "2023 Dec 10",
                "source": "Journal of Cool Science",
                "authors": [{"name": "Hong G"}, {"name": "Kim C"}],
                "articleids": [
                    {"idtype": "pubmed", "value": "12345"},
                    {"idtype": "doi", "value": "10.1016/j.coolsci.2023.10"},
                ],
            },
        }
    }

    mock_fetch_resp = MagicMock()
    mock_fetch_resp.status_code = 200
    mock_fetch_resp.text = """<?xml version="1.0" encoding="utf-8"?>
    <PubmedArticleSet>
        <PubmedArticle>
            <MedlineCitation>
                <PMID>12345</PMID>
            </MedlineCitation>
            <Article>
                <Abstract>
                    <AbstractText>This is a mocked abstract.</AbstractText>
                </Abstract>
            </Article>
        </PubmedArticle>
    </PubmedArticleSet>
    """

    # side_effect를 통해 두 번의 호출에 각각 매칭
    mock_get.side_effect = [mock_summary_resp, mock_fetch_resp]

    results = fetch_details(["12345"], email="test@example.com", api_key="testkey")

    assert len(results) == 1
    paper = results[0]
    assert paper["pmid"] == "12345"
    assert paper["title"] == "A Great Scientific Paper"
    assert paper["authors"] == "Hong G, Kim C"
    assert paper["journal"] == "Journal of Cool Science"
    assert paper["pub_date"] == "2023 Dec 10"
    assert paper["doi"] == "10.1016/j.coolsci.2023.10"
    assert paper["abstract"] == "This is a mocked abstract."
    assert paper["pubmed_url"] == "https://pubmed.ncbi.nlm.nih.gov/12345/"
    assert paper["doi_url"] == "https://doi.org/10.1016/j.coolsci.2023.10"

    assert mock_get.call_count == 2
