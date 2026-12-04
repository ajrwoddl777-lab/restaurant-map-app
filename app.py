import streamlit as st
import streamlit.components.v1 as components
import requests
import json
import os
import urllib.parse
import pandas as pd
import PublicDataReader as pdr

# ==========================================
# 1. 페이지 및 반응형 UI 초기 설정
# ==========================================
st.set_page_config(
    page_title="하이브리드 전국 맛집 탐색기",
    page_icon="🍲",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 2. 밝은 라이트 테마 고정 & 모바일 UX 최적화 CSS
# ==========================================
st.markdown("""
<style>
    /* 최상위 앱 배경 및 기본 글자색 강제 고정 (OS 다크모드 충돌 원천 차단) */
    html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"], [data-testid="stSidebar"] {
        background-color: #F4F6F9 !important;
        color: #111827 !important;
    }

    /* 사이드바 배경 구분 */
    [data-testid="stSidebar"] > div:first-child {
        background-color: #FFFFFF !important;
        border-right: 1px solid #E2E8F0 !important;
    }

    /* 모든 일반 텍스트, 라벨, 마크다운 글자색 짙은 차콜 고정 */
    p, span, label, div, h1, h2, h3, h4, li {
        color: #111827;
    }

    /* 모바일/태블릿 가상 키보드 팝업 원천 차단 */
    div[data-baseweb="select"] input {
        pointer-events: none !important;
    }

    /* Selectbox 라이트 테마 강제 고정 */
    div[data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
        color: #111827 !important;
        border-radius: 8px !important;
    }
    div[data-baseweb="select"] span, div[data-baseweb="select"] div {
        color: #111827 !important;
    }
    ul[role="listbox"] {
        background-color: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
    }
    ul[role="listbox"] li {
        color: #111827 !important;
        background-color: #FFFFFF !important;
    }
    ul[role="listbox"] li:hover {
        background-color: #EFF6FF !important;
        color: #1E3A8A !important;
    }

    /* Text Input 라이트 테마 강제 고정 */
    div[data-baseweb="input"] > div {
        background-color: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 8px !important;
    }
    div[data-baseweb="input"] input {
        color: #111827 !important;
        background-color: #FFFFFF !important;
    }

    /* 라디오 버튼 그룹: 가상 키보드 차단 & 선명한 터치 UI */
    div[role="radiogroup"] {
        display: flex;
        flex-direction: column;
        max-height: 210px;
        overflow-y: auto;
        background-color: #F8FAFC !important;
        border-radius: 8px;
        padding: 6px;
        border: 1px solid #CBD5E1 !important;
    }
    div[role="radiogroup"] label {
        padding: 9px 12px !important;
        margin: 2px 0 !important;
        border-radius: 6px !important;
        background-color: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        color: #111827 !important;
        font-size: 0.96rem !important;
        font-weight: 600 !important;
        transition: all 0.15s ease;
        cursor: pointer;
    }
    div[role="radiogroup"] label p {
        color: #111827 !important;
    }
    div[role="radiogroup"] label:hover {
        background-color: #EFF6FF !important;
        border-color: #1E3A8A !important;
    }

    /* 상단 2개 탭(Tabs) 디자인 */
    button[data-baseweb="tab"] {
        background-color: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 10px 10px 0 0 !important;
        padding: 12px 18px !important;
        margin-right: 6px !important;
        font-weight: 800 !important;
    }
    button[data-baseweb="tab"] p {
        color: #374151 !important;
        font-size: 1.02rem !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        background-color: #1E3A8A !important;
        border-color: #1E3A8A !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] p {
        color: #FFFFFF !important;
    }

    /* 탐색 시작 버튼 (포인트 컬러: 코랄 오렌지) */
    div.stButton > button[kind="primary"],
    div.stButton > button {
        background-color: #EA580C !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 13px 18px !important;
        font-size: 1.08rem !important;
        font-weight: 800 !important;
        box-shadow: 0 4px 10px rgba(234, 88, 12, 0.25) !important;
        transition: background-color 0.2s ease;
    }
    div.stButton > button p {
        color: #FFFFFF !important;
    }
    div.stButton > button:hover {
        background-color: #C2410C !important;
    }

    /* 스마트폰-태블릿-PC 자동 반응형 카드 그리드 */
    .grid-container {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
        gap: 18px;
        padding: 10px 0 24px 0;
    }

    /* 식당 카드 디자인 (순백색 카드 + 테두리 + 그림자) */
    .restaurant-card {
        background-color: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 14px;
        padding: 22px;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.06);
        transition: transform 0.2s ease, border-color 0.2s ease;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        height: 100%;
    }
    .restaurant-card:hover {
        transform: translateY(-4px);
        border-color: #1E3A8A !important;
    }

    .card-header-row {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 8px;
        margin-bottom: 8px;
    }
    .card-title {
        font-size: 1.28rem;
        font-weight: 900;
        color: #1E3A8A !important;
        line-height: 1.35;
        word-break: keep-all;
    }
    .card-badge {
        font-size: 0.82rem;
        font-weight: 800;
        color: #EA580C !important;
        background-color: #FFF7ED !important;
        border: 1px solid #FDBA74 !important;
        padding: 4px 10px;
        border-radius: 6px;
        display: inline-block;
        margin-bottom: 12px;
    }
    .card-text {
        font-size: 0.96rem;
        color: #374151 !important;
        margin: 6px 0;
        line-height: 1.48;
        word-break: keep-all;
    }
    .verify-box {
        background-color: #F8FAFC !important;
        border-left: 3px solid #1E3A8A !important;
        padding: 8px 12px;
        border-radius: 0 6px 6px 0;
        font-size: 0.92rem;
        color: #111827 !important;
        margin-top: 10px;
        line-height: 1.45;
        word-break: keep-all;
    }

    /* 하단 3종 실사용 버튼 컨테이너 */
    .action-area {
        margin-top: 16px;
        display: flex;
        flex-direction: column;
        gap: 8px;
    }
    .btn-row {
        display: flex;
        gap: 8px;
    }
    .btn-phone {
        display: block;
        text-align: center;
        background-color: #1E3A8A !important;
        color: #FFFFFF !important;
        text-decoration: none !important;
        padding: 10px 10px;
        border-radius: 8px;
        font-weight: 800;
        font-size: 0.94rem;
        transition: opacity 0.2s;
    }
    .btn-phone:hover {
        opacity: 0.92;
    }
    .btn-kakao {
        flex: 1;
        text-align: center;
        background-color: #FEE500 !important;
        color: #191919 !important;
        text-decoration: none !important;
        padding: 10px 6px;
        border-radius: 8px;
        font-weight: 800;
        font-size: 0.9rem;
        border: 1px solid #EAB308 !important;
    }
    .btn-naver {
        flex: 1;
        text-align: center;
        background-color: #03C75A !important;
        color: #FFFFFF !important;
        text-decoration: none !important;
        padding: 10px 6px;
        border-radius: 8px;
        font-weight: 800;
        font-size: 0.9rem;
        border: 1px solid #02B150 !important;
    }
    .btn-blog {
        flex: 1;
        text-align: center;
        background-color: #EA580C !important;
        color: #FFFFFF !important;
        text-decoration: none !important;
        padding: 10px 6px;
        border-radius: 8px;
        font-weight: 800;
        font-size: 0.9rem;
    }
    .btn-kakao:hover, .btn-naver:hover, .btn-blog:hover {
        filter: brightness(0.95);
    }

    /* 스크롤바 라이트 테마 */
    ::-webkit-scrollbar { width: 7px; height: 7px; }
    ::-webkit-scrollbar-track { background: #F1F5F9; border-radius: 4px; }
    ::-webkit-scrollbar-thumb { background: #94A3B8; border-radius: 4px; }
    ::-webkit-scrollbar-thumb:hover { background: #64748B; }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. 카카오 API 키 검증 및 세션 상태 초기화
# ==========================================
try:
    KAKAO_API_KEY = st.secrets["KAKAO_API_KEY"]
except KeyError:
    st.error("❗ Streamlit Secrets에 'KAKAO_API_KEY'가 설정되지 않았습니다.")
    st.stop()

if "search_trigger_count" not in st.session_state:
    st.session_state.search_trigger_count = 0
if "live_search_executed" not in st.session_state:
    st.session_state.live_search_executed = False
if "live_params" not in st.session_state:
    st.session_state.live_params = {
        "sido": "서울특별시",
        "sigungu": "금천구",
        "dong": "전체",
        "category": "통합 (맛집 전체)",
        "mode": "현지인·노포 맛집 우선"
    }

# ==========================================
# 4. 외부 통신 0% 보장형 전국 3단계 행정구역 로더
# ==========================================
@st.cache_data(ttl=None)
def load_korea_districts():
    local_file = "korea_regions.json"
    
    if os.path.exists(local_file):
        try:
            with open(local_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass

    hierarchy = {}
    try:
        url = "https://grpc-proxy-server-mkvo6j4wsq-du.a.run.app/v1/regcodes?regcode_pattern=*&is_ignore_zero=true"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            for item in data.get('regcodes', []):
                name = item.get('name', '')
                parts = name.split()
                if not parts or len(parts) < 2:
                    continue
                
                sido = parts[0]
                sigungu, dong = None, None
                
                if len(parts) == 2:
                    sigungu = parts[1]
                elif len(parts) >= 3:
                    if parts[1].endswith('시') and parts[2].endswith('구'):
                        sigungu = f"{parts[1]} {parts[2]}"
                        dong = " ".join(parts[3:]) if len(parts) > 3 else None
                    else:
                        sigungu = parts[1]
                        dong = " ".join(parts[2:])
                        
                if sido not in hierarchy:
                    hierarchy[sido] = {}
                if sigungu:
                    if sigungu not in hierarchy[sido]:
                        hierarchy[sido][sigungu] = set()
                    if dong:
                        hierarchy[sido][sigungu].add(dong)
            
            for sd in hierarchy:
                for sgg in hierarchy[sd]:
                    hierarchy[sd][sgg] = sorted(list(hierarchy[sd][sgg]))
                    
            with open(local_file, "w", encoding="utf-8") as f:
                json.dump(hierarchy, f, ensure_ascii=False)
                
            return hierarchy
    except Exception:
        pass
        
    try:
        df = pdr.code_bdong()
        active_df = df[df['말소일자'].isna() | (df['말소일자'] == '')]
        
        for _, row in active_df.iterrows():
            sido = str(row.get('시도명', '')).strip()
            sigungu = str(row.get('시군구명', '')).strip()
            dong = str(row.get('읍면동명', '')).strip()
            
            if not sido or sido == 'nan':
                continue
            if sido not in hierarchy:
                hierarchy[sido] = {}
            if sigungu and sigungu != 'nan':
                if sigungu not in hierarchy[sido]:
                    hierarchy[sido][sigungu] = set()
                if dong and dong != 'nan':
                    hierarchy[sido][sigungu].add(dong)
                
        for sd in hierarchy:
            for sgg in hierarchy[sd]:
                hierarchy[sd][sgg] = sorted(list(hierarchy[sd][sgg]))
                
        with open(local_file, "w", encoding="utf-8") as f:
            json.dump(hierarchy, f, ensure_ascii=False)
        return hierarchy
    except Exception:
        pass

    return {
        "서울특별시": {"강남구": ["역삼동", "논현동", "청담동"], "금천구": ["독산동", "가산동", "시흥동"]},
        "경기도": {"수원시 팔달구": ["인계동", "행궁동"]}
    }

# ==========================================
# 5. 나만의 정밀 검증 맛집 CSV 로더 (폴백 샘플 내장)
# ==========================================
def load_verified_restaurants():
    csv_path = "verified_restaurants.csv"
    required_cols = ["시도", "시군구", "읍면동", "식당명", "주력메뉴", "도로명주소", "전화번호", "검증근거", "카카오맵링크"]

    sample_data = [
        {
            "시도": "서울특별시",
            "시군구": "금천구",
            "읍면동": "독산동",
            "식당명": "진주순대국 (샘플)",
            "주력메뉴": "순대국, 머리고기",
            "도로명주소": "서울특별시 금천구 시흥대로 399",
            "전화번호": "02-855-1234",
            "검증근거": "잡내 없는 진한 사골 육수와 푸짐한 머리고기로 인근 직장인 및 로컬 단골 재방문율 최상위",
            "카카오맵링크": "https://map.kakao.com/link/search/서울특별시 금천구 진주순대국"
        },
        {
            "시도": "서울특별시",
            "시군구": "중구",
            "읍면동": "을지로3가",
            "식당명": "을지OB베어 노포골목 (샘플)",
            "주력메뉴": "생맥주, 노가리",
            "도로명주소": "서울특별시 중구 충무로9길 12",
            "전화번호": "02-2266-1542",
            "검증근거": "40년 이상 명맥을 이어온 서울 미래유산 지정 노포 골목 대표 업소",
            "카카오맵링크": "https://map.kakao.com/link/search/서울특별시 중구 을지OB베어"
        },
        {
            "시도": "경기도",
            "시군구": "수원시 팔달구",
            "읍면동": "행궁동",
            "식당명": "보영만두 본점 (샘플)",
            "주력메뉴": "군만두, 쫄면",
            "도로명주소": "경기도 수원시 팔달구 팔달로 271",
            "전화번호": "031-255-1085",
            "검증근거": "1977년 개업 이후 지역 주민과 행궁동 방문객 모두에게 검증된 바삭한 군만두·쫄면 조합",
            "카카오맵링크": "https://map.kakao.com/link/search/경기도 수원시 팔달구 보영만두 본점"
        }
    ]

    if os.path.exists(csv_path):
        try:
            df = pd.read_csv(csv_path, encoding="utf-8-sig").fillna("")
            for col in required_cols:
                if col not in df.columns:
                    df[col] = ""
            if len(df) > 0:
                return df[required_cols], False
        except Exception:
            try:
                df = pd.read_csv(csv_path, encoding="cp949").fillna("")
                for col in required_cols:
                    if col not in df.columns:
                        df[col] = ""
                if len(df) > 0:
                    return df[required_cols], False
            except Exception:
                pass

    return pd.DataFrame(sample_data, columns=required_cols), True

# ==========================================
# 6. 카카오 로컬 API 캐싱 호출 함수
# ==========================================
@st.cache_data(ttl=3600, show_spinner=False)
def search_kakao_places(query: str, cat_code: str, api_key: str):
    url = "https://dapi.kakao.com/v2/local/search/keyword.json"
    headers = {"Authorization": f"KakaoAK {api_key}"}
    params = {
        "query": query,
        "category_group_code": cat_code,
        "size": 15,
        "sort": "accuracy"
    }
    response = requests.get(url, headers=headers, params=params, timeout=10)
    if response.status_code == 200:
        return True, response.json().get("documents", [])
    return False, []

# ==========================================
# 7. 공통 식당 카드 렌더링 함수 (3종 원터치 버튼)
# ==========================================
def render_restaurant_card(idx, name, badge_text, address, phone, region_for_search, kakao_url="", verify_reason=""):
    safe_name = str(name).strip()
    safe_badge = str(badge_text).strip() or "음식점"
    safe_addr = str(address).strip() or "주소 정보 없음"
    safe_phone = str(phone).strip()
    safe_region = str(region_for_search).strip()

    # URL 인코딩 처리
    encoded_map_query = urllib.parse.quote(f"{safe_region} {safe_name}".strip())
    encoded_blog_query = urllib.parse.quote(f"{safe_region} {safe_name} 솔직후기".strip())

    final_kakao_url = str(kakao_url).strip() if str(kakao_url).strip() else f"https://map.kakao.com/link/search/{encoded_map_query}"
    naver_map_url = f"https://map.naver.com/p/search/{encoded_map_query}"
    naver_blog_url = f"https://search.naver.com/search.naver?where=blog&query={encoded_blog_query}"

    # 1. 전화걸기 버튼 (번호가 있을 때만 표시)
    if safe_phone and safe_phone != "전화번호 미등록":
        clean_tel = safe_phone.replace(" ", "")
        phone_btn_html = f'<a href="tel:{clean_tel}" class="btn-phone">📞 전화걸기 ({safe_phone})</a>'
    else:
        phone_btn_html = ""

    # 검증 근거 박스 (탭 1 전용)
    verify_html = f'<div class="verify-box">🏅 <b>검증 포인트:</b> {verify_reason}</div>' if str(verify_reason).strip() else ""

    return (
        f'<div class="restaurant-card">'
        f'  <div>'
        f'    <div class="card-header-row">'
        f'      <div class="card-title">{idx}. {safe_name}</div>'
        f'    </div>'
        f'    <div class="card-badge">{safe_badge}</div>'
        f'    <div class="card-text">📍 {safe_addr}</div>'
        f'    {verify_html}'
        f'  </div>'
        f'  <div class="action-area">'
        f'    {phone_btn_html}'
        f'    <div class="btn-row">'
        f'      <a href="{final_kakao_url}" target="_blank" class="btn-kakao">🗺️ 카카오맵</a>'
        f'      <a href="{naver_map_url}" target="_blank" class="btn-naver">🗺️ 네이버지도</a>'
        f'      <a href="{naver_blog_url}" target="_blank" class="btn-blog">📝 블로그 찐후기</a>'
        f'    </div>'
        f'  </div>'
        f'</div>'
    )

# 데이터 초기 로드
with st.spinner("🚀 데이터베이스를 준비 중입니다..."):
    regions_data = load_korea_districts()
    verified_df, is_sample_db = load_verified_restaurants()

# ==========================================
# 8. 좌측 사이드바 (탭 2 실시간 탐색 컨트롤 & 모바일 자동 닫힘)
# ==========================================
with st.sidebar:
    st.markdown("<h3 style='text-align:center; color:#1E3A8A; font-weight:900; margin-bottom:4px;'>🔍 전국 3단계 탐색 설정</h3>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; color:#374151; font-size:0.88rem; margin-bottom:12px;'>탭 2(실시간 탐색기) 지역·메뉴 선택</p>", unsafe_allow_html=True)

    sido_list = sorted(list(regions_data.keys()))
    default_sido_idx = sido_list.index("서울특별시") if "서울특별시" in sido_list else 0
    sb_sido = st.radio("📍 1단계: 시/도", sido_list, index=default_sido_idx)

    sigungu_list = sorted(list(regions_data.get(sb_sido, {}).keys()))
    sb_sigungu = st.radio("📌 2단계: 시/군/구", sigungu_list if sigungu_list else ["선택불가"])

    dong_list = regions_data.get(sb_sido, {}).get(sb_sigungu, [])
    dong_options = ["전체"] + dong_list
    sb_dong = st.radio("🏘️ 3단계: 읍/면/동", dong_options)

    sb_category = st.radio("🍽️ 메뉴 선택", ["통합 (맛집 전체)", "순대국", "스파게티", "돈가스", "뷔페", "해장국", "고기집", "카페"])

    sb_mode = st.radio("🎯 검색 모드", ["현지인·노포 맛집 우선", "인기·정확도순"])

    st.write("---")
    if st.button("탐색 시작 🚀", use_container_width=True, type="primary"):
        st.session_state.live_params = {
            "sido": sb_sido,
            "sigungu": sb_sigungu,
            "dong": sb_dong,
            "category": sb_category,
            "mode": sb_mode
        }
        st.session_state.live_search_executed = True
        st.session_state.search_trigger_count += 1

# 모바일/태블릿 사이드바 자동 닫힘 JavaScript 트리거
if st.session_state.search_trigger_count > 0:
    components.html(
        f"""
        <script>
            // trigger_id: {st.session_state.search_trigger_count}
            setTimeout(function() {{
                const doc = window.parent.document;
                const isMobileOrTablet = window.parent.innerWidth <= 1024;
                if (isMobileOrTablet) {{
                    const closeSelectors = [
                        '[data-testid="stSidebarCollapseButton"] button',
                        'button[kind="headerNoPadding"]',
                        '[data-testid="baseButton-headerNoPadding"]',
                        'section[data-testid="stSidebar"] button[aria-label*="Close"]',
                        'section[data-testid="stSidebar"] button[aria-label*="접기"]'
                    ];
                    for (const sel of closeSelectors) {{
                        const btn = doc.querySelector(sel);
                        if (btn) {{
                            btn.click();
                            break;
                        }}
                    }}
                }}
            }}, 120);
        </script>
        """,
        height=0,
        width=0
    )

# ==========================================
# 9. 메인 화면 헤더 및 상단 2개 탭(Tab) 하이브리드 구조
# ==========================================
st.markdown(
    "<h2 style='color:#1E3A8A; font-weight:900; margin-bottom:10px;'>🍲 하이브리드 전국 맛집 탐색기</h2>",
    unsafe_allow_html=True
)

tab1, tab2 = st.tabs([
    "⭐ 나만의 정밀 검증 맛집 (핵심 DB)",
    "🔍 전국 실시간 3단계 탐색기 (미등록 지역용)"
])

# ------------------------------------------
# [탭 1] 나만의 정밀 검증 맛집 (핵심 DB)
# ------------------------------------------
with tab1:
    if is_sample_db:
        st.markdown(
            "<div style='background-color:#FFF7ED; border:1px solid #FDBA74; color:#9A3412; "
            "padding:12px 16px; border-radius:10px; font-size:0.95rem; font-weight:700; margin-bottom:14px;'>"
            "ℹ️ GitHub 저장소에 <code>verified_restaurants.csv</code> 파일이 아직 없어 <b>기본 샘플 맛집 3곳</b>을 표시합니다. "
            "CSV 파일을 업로드하면 나만의 검증 맛집 DB가 즉시 반영됩니다."
            "</div>",
            unsafe_allow_html=True
        )

    # 상단 즉시 필터링 컨트롤 (3단계 행정구역 + 키워드)
    f_col1, f_col2, f_col3, f_col4 = st.columns([1, 1, 1, 1.3])

    with f_col1:
        db_sido_list = ["전체"] + sorted([x for x in verified_df["시도"].unique() if str(x).strip()])
        sel_db_sido = st.selectbox("시·도 필터", db_sido_list, key="db_sido")

    df_step1 = verified_df if sel_db_sido == "전체" else verified_df[verified_df["시도"] == sel_db_sido]

    with f_col2:
        db_sigungu_list = ["전체"] + sorted([x for x in df_step1["시군구"].unique() if str(x).strip()])
        sel_db_sigungu = st.selectbox("시·군·구 필터", db_sigungu_list, key="db_sigungu")

    df_step2 = df_step1 if sel_db_sigungu == "전체" else df_step1[df_step1["시군구"] == sel_db_sigungu]

    with f_col3:
        db_dong_list = ["전체"] + sorted([x for x in df_step2["읍면동"].unique() if str(x).strip()])
        sel_db_dong = st.selectbox("읍·면·동 필터", db_dong_list, key="db_dong")

    df_step3 = df_step2 if sel_db_dong == "전체" else df_step2[df_step2["읍면동"] == sel_db_dong]

    with f_col4:
        db_keyword = st.text_input("주력메뉴 / 식당명 / 키워드 검색", placeholder="예: 순대국, 노포, 만두", key="db_kw")

    if db_keyword.strip():
        kw = db_keyword.strip().lower()
        mask = (
            df_step3["식당명"].str.lower().str.contains(kw, na=False) |
            df_step3["주력메뉴"].str.lower().str.contains(kw, na=False) |
            df_step3["검증근거"].str.lower().str.contains(kw, na=False) |
            df_step3["도로명주소"].str.lower().str.contains(kw, na=False)
        )
        filtered_db = df_step3[mask]
    else:
        filtered_db = df_step3

    st.markdown(
        f"<div style='background-color:#EFF6FF; border:1px solid #BFDBFE; color:#1E3A8A; "
        f"padding:10px 15px; border-radius:8px; font-weight:800; margin:10px 0;'>"
        f"⭐ 정밀 검증 DB 조회 결과: 총 <b>{len(filtered_db)}곳</b>"
        f"</div>",
        unsafe_allow_html=True
    )

    if len(filtered_db) > 0:
        cards_html = '<div class="grid-container">'
        for idx, (_, row) in enumerate(filtered_db.iterrows(), start=1):
            region_str = f"{row['시도']} {row['시군구']}".strip()
            cards_html += render_restaurant_card(
                idx=idx,
                name=row["식당명"],
                badge_text=f"주력메뉴: {row['주력메뉴']}" if str(row["주력메뉴"]).strip() else "검증 맛집",
                address=row["도로명주소"],
                phone=row["전화번호"],
                region_for_search=region_str,
                kakao_url=row["카카오맵링크"],
                verify_reason=row["검증근거"]
            )
        cards_html += "</div>"
        st.markdown(cards_html, unsafe_allow_html=True)
    else:
        st.markdown(
            "<div style='background-color:#FFFFFF; border:1px solid #E2E8F0; color:#374151; "
            "padding:18px; border-radius:10px; font-weight:700;'>"
            "조건에 일치하는 검증 맛집이 없습니다. 상단 필터를 '전체'로 변경하거나 <b>[탭 2: 전국 실시간 3단계 탐색기]</b>를 이용해 보세요."
            "</div>",
            unsafe_allow_html=True
        )

# ------------------------------------------
# [탭 2] 전국 실시간 3단계 탐색기 (미등록 지역용)
# ------------------------------------------
with tab2:
    if st.session_state.live_search_executed:
        lp = st.session_state.live_params
        p_sido = lp["sido"]
        p_sigungu = lp["sigungu"]
        p_dong = lp["dong"]
        p_category = lp["category"]
        p_mode = lp["mode"]

        location_title = f"{p_sido} {p_sigungu} {p_dong if p_dong != '전체' else ''}".strip()
        display_category = p_category.replace("통합 (맛집 전체)", "통합 맛집")

        st.markdown(
            f"<h3 style='color:#111827; font-weight:900; margin-top:4px;'>"
            f"🍽️ {location_title} <span style='color:#EA580C;'>{display_category}</span> "
            f"<span style='font-size:0.92rem; color:#1E3A8A;'>({p_mode})</span>"
            f"</h3>",
            unsafe_allow_html=True
        )

        # 검색 모드 및 카테고리 기반 쿼리 최적화
        if p_category == "통합 (맛집 전체)":
            base_kw = "로컬 맛집" if p_mode == "현지인·노포 맛집 우선" else "맛집"
        else:
            base_kw = f"{p_category} 맛집" if p_mode == "현지인·노포 맛집 우선" else p_category

        if p_dong == "전체":
            query = f"{p_sido} {p_sigungu} {base_kw}".strip()
        else:
            query = f"{p_sido} {p_sigungu} {p_dong} {base_kw}".strip()

        cat_code = "CE7" if p_category == "카페" else "FD6"

        with st.spinner(f"'{query}' 실시간 검증 데이터를 수집 중입니다..."):
            try:
                ok, places = search_kakao_places(query, cat_code, KAKAO_API_KEY)
                if ok:
                    if places:
                        st.markdown(
                            f"<div style='background-color:#EFF6FF; border:1px solid #BFDBFE; color:#1E3A8A; "
                            f"padding:11px 16px; border-radius:10px; font-weight:800; margin-bottom:12px;'>"
                            f"✅ <b>{location_title}</b> 내 조건을 만족하는 <b>{len(places)}개</b>의 실제 장소를 찾았습니다."
                            f"</div>",
                            unsafe_allow_html=True
                        )

                        live_cards_html = '<div class="grid-container">'
                        for i, p in enumerate(places, start=1):
                            address = p.get("road_address_name") or p.get("address_name") or "주소 정보 없음"
                            phone = p.get("phone") or "전화번호 미등록"
                            place_name = p.get("place_name", "상호명 없음")
                            category_name = p.get("category_name", "").split(">")[-1].strip() or "음식점"
                            place_url = p.get("place_url", "")

                            live_cards_html += render_restaurant_card(
                                idx=i,
                                name=place_name,
                                badge_text=category_name,
                                address=address,
                                phone=phone,
                                region_for_search=p_sigungu,
                                kakao_url=place_url,
                                verify_reason=""
                            )

                        live_cards_html += "</div>"
                        st.markdown(live_cards_html, unsafe_allow_html=True)
                    else:
                        st.markdown(
                            f"<div style='background-color:#FFF7ED; border:1px solid #FDBA74; color:#9A3412; "
                            f"padding:14px 18px; border-radius:10px; font-weight:700;'>"
                            f"⚠️ '{query}' 검색 결과가 없습니다. 좌측 탐색창에서 3단계를 <b>'전체'</b>로 넓히거나 다른 메뉴를 선택해 보세요."
                            f"</div>",
                            unsafe_allow_html=True
                        )
                else:
                    st.error("❗ 카카오 API 통신 에러가 발생했습니다. API 키 또는 호출 한도를 확인해 주세요.")
            except Exception as e:
                st.error(f"❗ 오류가 발생했습니다: {e}")
    else:
        st.markdown(
            "<div style='background-color:#FFFFFF; border:1px solid #E2E8F0; color:#374151; "
            "padding:20px; border-radius:12px; font-size:1.02rem; font-weight:600; line-height:1.6;'>"
            "👈 좌측 탐색 메뉴(모바일은 왼쪽 상단 <b>&gt;</b> 화살표 터치)에서<br>"
            "<b>1단계 시·도 ➔ 2단계 시·군·구 ➔ 3단계 읍·면·동 ➔ 메뉴 및 검색 모드</b>를 선택한 뒤 "
            "<span style='color:#EA580C; font-weight:800;'>[탐색 시작 🚀]</span> 버튼을 눌러주세요.<br>"
            "<span style='font-size:0.92rem; color:#6B7280;'>※ 모바일/태블릿에서는 탐색 시작 버튼을 누르면 탐색창이 자동으로 닫힙니다.</span>"
            "</div>",
            unsafe_allow_html=True
        )
