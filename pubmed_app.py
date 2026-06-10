import streamlit as st
from suppl.pubmed_client import search_pubmed, fetch_details

# 1. 페이지 설정
st.set_page_config(
    page_title="PubMed Scholar Pro",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. 프리미엄 CSS 스타일 주입
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');

    /* 글로벌 폰트 및 기본 마진 */
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    /* 타이틀 텍스트 그라데이션 */
    .title-gradient {
        background: linear-gradient(135deg, #00FFCC 0%, #FF007F 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3.2rem;
        font-weight: 800;
        margin-bottom: 0.2rem;
        text-align: center;
        letter-spacing: -0.03em;
    }
    
    .subtitle {
        color: #B0B0D0;
        font-size: 1.15rem;
        text-align: center;
        margin-bottom: 2.5rem;
        font-weight: 300;
    }
    
    /* 논문 리스트 카드 레이아웃 */
    .paper-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 24px;
        margin-top: 10px;
        margin-bottom: 12px;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.2);
        backdrop-filter: blur(5px);
        -webkit-backdrop-filter: blur(5px);
        transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
    }
    
    .paper-card:hover {
        transform: translateY(-4px);
        border-color: rgba(0, 255, 204, 0.4);
        box-shadow: 0 12px 40px rgba(0, 255, 204, 0.12);
        background: rgba(255, 255, 255, 0.05);
    }
    
    .paper-title {
        color: #FFFFFF;
        font-size: 1.35rem;
        font-weight: 600;
        margin-bottom: 8px;
        line-height: 1.4;
    }
    
    .paper-authors {
        color: #CBD5E0;
        font-size: 0.95rem;
        margin-bottom: 12px;
        font-style: italic;
    }
    
    .paper-meta {
        display: flex;
        flex-wrap: wrap;
        gap: 12px;
        font-size: 0.85rem;
        color: #A0AEC0;
        margin-bottom: 15px;
    }
    
    .meta-item {
        background: rgba(255, 255, 255, 0.06);
        padding: 5px 12px;
        border-radius: 8px;
        border: 1px solid rgba(255, 255, 255, 0.05);
        font-weight: 500;
    }
    
    .link-container {
        display: flex;
        gap: 10px;
        margin-bottom: 5px;
    }
    
    /* 링크 버튼 디자인 */
    .link-btn {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        padding: 8px 18px;
        border-radius: 10px;
        font-size: 0.85rem;
        font-weight: 600;
        text-decoration: none !important;
        transition: all 0.2s ease;
    }
    
    .btn-pubmed {
        background: linear-gradient(135deg, #3182CE, #2B6CB0);
        color: white !important;
        box-shadow: 0 4px 12px rgba(49, 130, 206, 0.2);
    }
    
    .btn-pubmed:hover {
        background: linear-gradient(135deg, #4299E1, #3182CE);
        transform: scale(1.02);
        box-shadow: 0 6px 16px rgba(49, 130, 206, 0.35);
    }
    
    .btn-doi {
        background: rgba(255, 255, 255, 0.08);
        color: #E2E8F0 !important;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .btn-doi:hover {
        background: rgba(255, 255, 255, 0.15);
        color: white !important;
        transform: scale(1.02);
    }
</style>
""", unsafe_allow_html=True)

# 3. 사이드바 설정
st.sidebar.markdown("### ⚙️ NCBI API 설정")
email = st.sidebar.text_input(
    "NCBI Email (선택)", 
    placeholder="user@example.com", 
    help="NCBI 정책상 과도한 호출 차단을 방지하기 위해 이메일 주소 입력을 권장합니다."
)
api_key = st.sidebar.text_input(
    "NCBI API Key (선택)", 
    type="password", 
    placeholder="API Key 입력...", 
    help="NCBI API Key를 사용하면 분당 더 많은 요청을 처리할 수 있습니다."
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🔍 검색 필터")
retmax = st.sidebar.slider("검색 결과 개수", min_value=5, max_value=50, value=10, step=5)
sort_option = st.sidebar.selectbox(
    "정렬 방식", 
    options=["관련성 높은 순 (Relevance)", "최신 순 (Most Recent)"],
    index=0
)
sort = "relevance" if "Relevance" in sort_option else "pub_date"

# 4. 헤더 레이아웃
st.markdown('<div class="title-gradient">PubMed Scholar Pro</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">NCBI PubMed 데이터베이스 연동 실시간 의학 및 생명과학 논문 검색 포털</div>', unsafe_allow_html=True)

# 5. 메인 검색 UI
# st.text_input 제출 처리를 위해 session_state 사용
if 'search_query' not in st.session_state:
    st.session_state.search_query = ""

def trigger_search():
    st.session_state.trigger_flag = True

col1, col2 = st.columns([6, 1])
with col1:
    query = st.text_input(
        "검색어 입력", 
        placeholder="예: 'Alzheimer immunotherapy', 'Cancer CAR-T', 'CRISPR Cas9'",
        label_visibility="collapsed",
        key="search_input_val"
    )
with col2:
    search_clicked = st.button("검색", use_container_width=True, type="primary", on_click=trigger_search)

# 검색 실행 및 결과 출력
# 엔터키 입력 또는 검색 버튼 클릭 시 동작
should_search = search_clicked or (st.session_state.get('trigger_flag', False)) or (query and query != st.session_state.search_query)

if should_search:
    st.session_state.trigger_flag = False
    st.session_state.search_query = query
    
    if not query.strip():
        st.warning("⚠️ 검색어를 입력해 주세요.")
    else:
        with st.spinner("🧬 PubMed 데이터베이스에서 논문을 검색 중입니다..."):
            pmids = search_pubmed(
                query=query, 
                retmax=retmax, 
                sort=sort, 
                email=email if email else None, 
                api_key=api_key if api_key else None
            )
            
            if not pmids:
                st.info("ℹ️ 검색 결과가 존재하지 않습니다. 다른 검색어로 시도해 보세요.")
            else:
                papers = fetch_details(
                    pmids=pmids, 
                    email=email if email else None, 
                    api_key=api_key if api_key else None
                )
                
                if not papers:
                    st.error("❌ 논문 정보를 가져오는 데 실패했습니다.")
                else:
                    st.success(f"✅ 검색 완료: 총 {len(papers)}개의 결과를 찾았습니다.")
                    st.markdown("### 📄 논문 검색 결과")
                    st.markdown("---")
                    
                    for idx, paper in enumerate(papers):
                        # 논문 정보 카드 렌더링
                        card_html = f"""
                        <div class="paper-card">
                            <div class="paper-title">{idx+1}. {paper['title']}</div>
                            <div class="paper-authors">{paper['authors']}</div>
                            <div class="paper-meta">
                                <span class="meta-item">🧬 PMID: {paper['pmid']}</span>
                                <span class="meta-item">📖 Journal: {paper['journal']}</span>
                                <span class="meta-item">📅 Date: {paper['pub_date']}</span>
                            </div>
                            <div class="link-container">
                                <a class="link-btn btn-pubmed" href="{paper['pubmed_url']}" target="_blank">PubMed에서 보기</a>
                                {'<a class="link-btn btn-doi" href="' + paper['doi_url'] + '" target="_blank">DOI 링크</a>' if paper['doi'] else ''}
                            </div>
                        </div>
                        """
                        st.markdown(card_html, unsafe_allow_html=True)
                        
                        # 초록은 접이식 영역으로 깔끔하게 연동
                        with st.expander("📝 초록(Abstract) 보기", expanded=False):
                            st.markdown(paper['abstract'])
                        st.markdown("<div style='margin-bottom: 20px;'></div>", unsafe_allow_html=True)
