# PubMed Scholar Pro

이 애플리케이션은 NCBI PubMed API(E-utilities REST API)를 연동하여 실시간으로 의학 및 생명과학 분야의 논문을 검색할 수 있는 독립형 Streamlit 웹 애플리케이션입니다.

`main.py`와 완전히 무관하게 작동하도록 개발되었으며, 사용자 편의를 극대화한 세련된 카드 레이아웃과 반응형 UI를 제공합니다.

---

## 주요 기능

1. **실시간 논문 검색**: 키워드를 입력해 PubMed 데이터베이스의 최신 논문을 즉시 검색합니다.
2. **검색 필터링**: 결과 수 제한(5 ~ 50개) 및 정렬 방식(관련성 높은 순, 최신 순)을 사이드바에서 손쉽게 조작할 수 있습니다.
3. **NCBI API Credential 지원**: 필요 시 본인의 NCBI Email 및 API Key를 사이드바를 통해 입력하여 요청 제한 한도를 해제할 수 있습니다.
4. **상세 정보 시각화**: 논문 제목, 저자, 저널명, 출판일을 카드 컴포넌트로 정리하여 보여주며, PubMed 및 DOI 원문 링크 버튼을 제공합니다.
5. **초록(Abstract) 아코디언**: 각 논문의 초록을 아코디언(`st.expander`) 구조로 제공하여 필요한 논문의 정보만 쾌적하게 읽을 수 있습니다.

---

## 기술 스택

- **Python 3.12**
- **Streamlit** (웹 UI 프레임워크)
- **Requests** (NCBI E-utilities API 통신용)
- **Pytest** (테스트 검증)

---

## 실행 방법

### 1. 패키지 의존성 동기화
`uv` 환경 관리 도구를 이용하여 필요한 의존성을 설치/동기화합니다.
```bash
uv sync
```

### 2. Streamlit 웹 애플리케이션 실행
독립형 웹 애플리케이션인 `pubmed_app.py`를 기동합니다.
```bash
uv run streamlit run pubmed_app.py
```
명령어를 실행하면 자동으로 브라우저 창이 열리며, 열리지 않을 경우 콘솔에 출력된 주소(기본값: `http://localhost:8501`)로 접속합니다.

---

## 개발자 가이드

### 프로젝트 구조

```text
suppl/
├── .venv/                  # uv 가상환경
├── suppl/
│   ├── __init__.py         # 패키지 선언
│   └── pubmed_client.py    # PubMed API 연동 모듈 (Backend)
├── tests/
│   └── test_pubmed_client.py  # API 모듈 유닛 테스트
├── main.py                 # (기본 진입점, 독립 유지)
├── pubmed_app.py           # Streamlit 웹 UI 진입점
├── pyproject.toml          # 프로젝트 의존성 및 메타데이터
└── README.md               # 설명서 문서
```

### 테스트 실행

Mocking을 활용해 네트워크 연결 없이도 안전하게 작동하도록 구성된 유닛 테스트를 실행합니다.

**Windows (PowerShell)**:
```powershell
$env:PYTHONPATH="."
uv run pytest
```

**macOS / Linux**:
```bash
PYTHONPATH=. uv run pytest
```

---

* **작성 시간**: 2026-06-10 20:18:44
* **작성자**: Antigravity (Gemini 3.5 Flash)
