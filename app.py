import streamlit as st
import streamlit.components.v1 as components
from streamlit_js_eval import get_geolocation
import requests
import json
import math
import os
import csv
import io
import base64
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
# 2. 밝은 라이트 테마 고정 & 모바일 사이드바 쏠림 차단 + 단계별 5줄 세로 스크롤 CSS
# ==========================================
st.markdown("""
<style>
    /* [1] 최상위 뷰포트 및 메인 영역: 좌우 밀림(빈칸 노출) 엄격 차단 */
    html, body {
        background-color: #F4F6F9 !important;
        color: #111827 !important;
        overflow-x: hidden !important;
        max-width: 100vw !important;
        width: 100vw !important;
        margin: 0 !important;
        padding: 0 !important;
        overscroll-behavior-x: none !important;
    }

    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stAppViewBlockContainer"],
    [data-testid="stMain"],
    section.main,
    .main .block-container {
        background-color: #F4F6F9 !important;
        color: #111827 !important;
        overflow-x: hidden !important;
        max-width: 100% !important;
        box-sizing: border-box !important;
        overscroll-behavior-x: none !important;
    }

    [data-testid="stHeader"] {
        background-color: #F4F6F9 !important;
        color: #111827 !important;
        max-width: 100vw !important;
        overflow-x: hidden !important;
    }

    /* [2] 탐색설정(사이드바) 컨테이너: 모바일에서 반쪽만 남고 한쪽으로 쏠리는 렌더링 버그 차단 */
    [data-testid="stSidebar"],
    section[data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
        color: #111827 !important;
        overflow-x: hidden !important;
        overscroll-behavior-x: none !important;
    }

    @media (max-width: 767px) {
        section[data-testid="stSidebar"][aria-expanded="true"] {
            min-width: 85vw !important;
            width: 85vw !important;
            max-width: 360px !important;
            transform: none !important;
            left: 0 !important;
        }
    }

    [data-testid="stSidebar"] > div:first-child,
    [data-testid="stSidebarContent"],
    [data-testid="stSidebarUserContent"] {
        background-color: #FFFFFF !important;
        border-right: 1px solid #E2E8F0 !important;
        overflow-x: hidden !important;
        width: 100% !important;
        max-width: 100% !important;
        box-sizing: border-box !important;
        overscroll-behavior-x: none !important;
    }

    /* 모든 일반 텍스트, 라벨, 마크다운 글자색 짙은 차콜 고정 */
    p, span, label, div, h1, h2, h3, h4, li {
        color: #111827;
        box-sizing: border-box;
    }

    /* 모바일/태블릿 가상 키보드 팝업 원천 차단 (선택창 전용) */
    div[data-baseweb="select"] input {
        pointer-events: none !important;
    }

    /* Selectbox 라이트 테마 강제 고정 */
    div[data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
        color: #111827 !important;
        border-radius: 8px !important;
        max-width: 100% !important;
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
        max-width: 100% !important;
    }
    div[data-baseweb="input"] input {
        color: #111827 !important;
        background-color: #FFFFFF !important;
    }

    /* Expander 라이트 테마 강제 고정 */
    [data-testid="stExpander"] {
        background-color: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 10px !important;
        max-width: 100% !important;
        overflow-x: hidden !important;
    }
    [data-testid="stExpander"] summary {
        background-color: #EFF6FF !important;
        border-radius: 8px !important;
    }
    [data-testid="stExpander"] summary p {
        color: #1E3A8A !important;
        font-weight: 800 !important;
    }

    /* [3] 라디오 버튼 그룹: 각 단계별 약 5줄 높이(215px) + 1열 꽉 찬 세로 스크롤 고정 */
    div[role="radiogroup"] {
        display: flex !important;
        flex-direction: column !important;
        flex-wrap: nowrap !important;
        height: auto !important;
        max-height: 215px !important;
        overflow-y: auto !important;
        overflow-x: hidden !important;
        -webkit-overflow-scrolling: touch !important;
        overscroll-behavior-y: contain !important;
        overscroll-behavior-x: none !important;
        touch-action: pan-y !important;
        width: 100% !important;
        min-width: 100% !important;
        max-width: 100% !important;
        gap: 4px !important;
        background-color: #F8FAFC !important;
        border-radius: 10px !important;
        padding: 6px !important;
        border: 1px solid #CBD5E1 !important;
    }
    div[role="radiogroup"] label {
        display: flex !important;
        align-items: center !important;
        width: 100% !important;
        min-width: 100% !important;
        max-width: 100% !important;
        min-height: 36px !important;
        padding: 7px 12px !important;
        margin: 0 !important;
        border-radius: 7px !important;
        background-color: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        color: #111827 !important;
        font-size: 0.96rem !important;
        font-weight: 600 !important;
        line-height: 1.3 !important;
        transition: all 0.15s ease;
        cursor: pointer;
    }
    div[role="radiogroup"] label > div:last-child {
        width: 100% !important;
        overflow: visible !important;
    }
    div[role="radiogroup"] label p {
        color: #111827 !important;
        font-size: 0.96rem !important;
        font-weight: 600 !important;
        line-height: 1.3 !important;
        margin: 0 !important;
        white-space: normal !important;
        word-break: keep-all !important;
    }
    div[role="radiogroup"] label:hover,
    div[role="radiogroup"] label:has(input:checked) {
        background-color: #EFF6FF !important;
        border-color: #1E3A8A !important;
    }
    div[role="radiogroup"] label:has(input:checked) p,
    div[role="radiogroup"] label:has(input:checked) span {
        color: #1E3A8A !important;
        font-weight: 800 !important;
    }

    /* 상단 2개 탭(Tabs) 디자인 (가로 넘침 방지) */
    div[data-baseweb="tab-list"] {
        max-width: 100% !important;
        overflow-x: hidden !important;
        flex-wrap: wrap !important;
        gap: 6px !important;
    }
    button[data-baseweb="tab"] {
        background-color: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 10px 10px 0 0 !important;
        padding: 10px 14px !important;
        margin-right: 0 !important;
        font-weight: 800 !important;
    }
    button[data-baseweb="tab"] p {
        color: #374151 !important;
        font-size: 0.98rem !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        background-color: #1E3A8A !important;
        border-color: #1E3A8A !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] p {
        color: #FFFFFF !important;
    }

    /* 기본 버튼(Primary: 코랄 오렌지 / Secondary: 네이비 테두리) */
    div.stButton > button[kind="primary"] {
        background-color: #EA580C !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 12px 16px !important;
        font-size: 1.04rem !important;
        font-weight: 800 !important;
        box-shadow: 0 3px 8px rgba(234, 88, 12, 0.22) !important;
    }
    div.stButton > button[kind="primary"] p {
        color: #FFFFFF !important;
    }
    div.stButton > button[kind="primary"]:hover {
        background-color: #C2410C !important;
    }

    div.stButton > button[kind="secondary"] {
        background-color: #EFF6FF !important;
        color: #1E3A8A !important;
        border: 1.5px solid #1E3A8A !important;
        border-radius: 8px !important;
        padding: 9px 12px !important;
        font-size: 0.95rem !important;
        font-weight: 800 !important;
    }
    div.stButton > button[kind="secondary"] p {
        color: #1E3A8A !important;
    }
    div.stButton > button[kind="secondary"]:hover {
        background-color: #DBEAFE !important;
    }

    /* 스마트폰-태블릿-PC 자동 반응형 카드 그리드 (탭 1 전용) */
    .grid-container {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(290px, 1fr));
        gap: 16px;
        padding: 10px 0 24px 0;
        width: 100%;
        max-width: 100%;
    }

    /* 식당 카드 디자인 (순백색 카드 + 테두리 + 그림자) */
    .restaurant-card {
        background-color: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 14px;
        padding: 18px;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.06);
        transition: transform 0.2s ease, border-color 0.2s ease;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        height: 100%;
        width: 100%;
        max-width: 100%;
        overflow-x: hidden;
    }
    .restaurant-card:hover {
        transform: translateY(-3px);
        border-color: #1E3A8A !important;
    }

    .card-title {
        font-size: 1.24rem;
        font-weight: 900;
        color: #1E3A8A !important;
        line-height: 1.35;
        margin-bottom: 8px;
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
    .card-dist-badge {
        font-size: 0.82rem;
        font-weight: 800;
        color: #1E3A8A !important;
        background-color: #EFF6FF !important;
        border: 1px solid #93C5FD !important;
        padding: 4px 10px;
        border-radius: 6px;
        display: inline-block;
        margin-bottom: 12px;
        margin-left: 6px;
    }
    .card-text {
        font-size: 0.95rem;
        color: #374151 !important;
        margin: 5px 0;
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

    /* 하단 실사용 버튼 컨테이너 */
    .action-area {
        margin-top: 16px;
        display: flex;
        flex-direction: column;
        gap: 8px;
        width: 100%;
    }
    .btn-row {
        display: flex;
        gap: 6px;
        width: 100%;
    }
    .btn-phone {
        display: block;
        text-align: center;
        background-color: #1E3A8A !important;
        color: #FFFFFF !important;
        text-decoration: none !important;
        padding: 9px 10px;
        border-radius: 8px;
        font-weight: 800;
        font-size: 0.93rem;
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
        padding: 9px 4px;
        border-radius: 8px;
        font-weight: 800;
        font-size: 0.85rem;
        border: 1px solid #EAB308 !important;
        white-space: nowrap;
    }
    .btn-naver {
        flex: 1;
        text-align: center;
        background-color: #03C75A !important;
        color: #FFFFFF !important;
        text-decoration: none !important;
        padding: 9px 4px;
        border-radius: 8px;
        font-weight: 800;
        font-size: 0.85rem;
        border: 1px solid #02B150 !important;
        white-space: nowrap;
    }
    .btn-blog {
        flex: 1;
        text-align: center;
        background-color: #EA580C !important;
        color: #FFFFFF !important;
        text-decoration: none !important;
        padding: 9px 4px;
        border-radius: 8px;
        font-weight: 800;
        font-size: 0.85rem;
        white-space: nowrap;
    }
    .btn-kakao:hover, .btn-naver:hover, .btn-blog:hover {
        filter: brightness(0.95);
    }

    /* GPS 활성화 시 노출되는 도보/대중교통/자가용 길찾기 버튼 */
    .btn-walk {
        flex: 1;
        text-align: center;
        background-color: #ECFDF5 !important;
        color: #065F46 !important;
        text-decoration: none !important;
        padding: 8px 4px;
        border-radius: 8px;
        font-weight: 800;
        font-size: 0.84rem;
        border: 1px solid #6EE7B7 !important;
        white-space: nowrap;
    }
    .btn-transit {
        flex: 1;
        text-align: center;
        background-color: #EFF6FF !important;
        color: #1E3A8A !important;
        text-decoration: none !important;
        padding: 8px 4px;
        border-radius: 8px;
        font-weight: 800;
        font-size: 0.84rem;
        border: 1px solid #93C5FD !important;
        white-space: nowrap;
    }
    .btn-car {
        flex: 1;
        text-align: center;
        background-color: #F1F5F9 !important;
        color: #0F172A !important;
        text-decoration: none !important;
        padding: 8px 4px;
        border-radius: 8px;
        font-weight: 800;
        font-size: 0.84rem;
        border: 1px solid #CBD5E1 !important;
        white-space: nowrap;
    }
    .btn-walk:hover, .btn-transit:hover, .btn-car:hover {
        filter: brightness(0.95);
    }

    /* 스크롤바 라이트 테마 */
    ::-webkit-scrollbar { width: 6px; height: 0px; }
    ::-webkit-scrollbar-track { background: #F1F5F9; border-radius: 4px; }
    ::-webkit-scrollbar-thumb { background: #94A3B8; border-radius: 4px; }
    ::-webkit-scrollbar-thumb:hover { background: #64748B; }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. API 키 & GitHub 저장소 설정 검증
# ==========================================
try:
    KAKAO_API_KEY = st.secrets["KAKAO_API_KEY"]
except KeyError:
    st.error("❗ Streamlit Secrets에 'KAKAO_API_KEY'가 설정되지 않았습니다.")
    st.stop()

GITHUB_TOKEN = st.secrets.get("GITHUB_TOKEN", "")
GITHUB_REPO = st.secrets.get("GITHUB_REPO", "ajrwoddl777-lab/restaurant-map-app")
CSV_FILE_PATH = "verified_restaurants.csv"
REQUIRED_COLS = ["시도", "시군구", "읍면동", "식당명", "주력메뉴", "도로명주소", "전화번호", "검증근거", "카카오맵링크"]

if "search_trigger_count" not in st.session_state:
    st.session_state.search_trigger_count = 0
if "close_sidebar_count" not in st.session_state:
    st.session_state.close_sidebar_count = 0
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
if "pending_register" not in st.session_state:
    st.session_state.pending_register = None
if "gps_active" not in st.session_state:
    st.session_state.gps_active = False
if "gps_pending_register" not in st.session_state:
    st.session_state.gps_pending_register = None
if "user_coords" not in st.session_state:
    st.session_state.user_coords = None
if "db_gps_active" not in st.session_state:
    st.session_state.db_gps_active = False

# ==========================================
# 4. 주소 행정구역 정규화 & 직선 거리(km) 계산 유틸리티
# ==========================================
SIDO_NORMALIZE_MAP = {
    "서울": "서울특별시",
    "부산": "부산광역시",
    "대구": "대구광역시",
    "인천": "인천광역시",
    "광주": "광주광역시",
    "대전": "대전광역시",
    "울산": "울산광역시",
    "세종": "세종특별자치시",
    "세종특별자치시": "세종특별자치시",
    "경기": "경기도",
    "강원": "강원특별자치도",
    "강원도": "강원특별자치도",
    "충북": "충청북도",
    "충남": "충청남도",
    "전북": "전북특별자치도",
    "전라북도": "전북특별자치도",
    "전남": "전라남도",
    "경북": "경상북도",
    "경남": "경상남도",
    "제주": "제주특별자치도",
    "제주도": "제주특별자치도"
}

def parse_kakao_address_parts(road_addr: str, jibun_addr: str):
    """카카오 API 주소 문자열에서 (시도, 시군구, 읍면동)을 정확히 추출·정규화합니다."""
    base = jibun_addr.strip() if jibun_addr.strip() else road_addr.strip()
    parts = base.split()
    sido, sigungu, dong = "", "", ""

    if len(parts) >= 1:
        raw_sido = parts[0]
        sido = SIDO_NORMALIZE_MAP.get(raw_sido, raw_sido)

    if len(parts) >= 2:
        if sido == "세종특별자치시":
            sigungu = "세종시"
            dong = parts[1] if parts[1].endswith(("동", "읍", "면")) else ""
        elif len(parts) >= 3 and parts[1].endswith("시") and parts[2].endswith("구"):
            sigungu = f"{parts[1]} {parts[2]}"
            if len(parts) >= 4 and parts[3].endswith(("동", "읍", "면", "가")):
                dong = parts[3]
        else:
            sigungu = parts[1]
            if len(parts) >= 3 and parts[2].endswith(("동", "읍", "면", "가")):
                dong = parts[2]

    return sido, sigungu, dong

def calculate_distance_value(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """거리순 정렬을 위해 두 좌표 간의 직선 거리(km)를 실수(float)로 반환합니다."""
    try:
        r = 6371.0
        phi1, phi2 = math.radians(lat1), math.radians(lat2)
        dphi = math.radians(lat2 - lat1)
        dlambda = math.radians(lng2 - lng1)
        a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
        return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    except Exception:
        return 999999.0

def calculate_distance_km(lat1: float, lng1: float, lat2: float, lng2: float) -> str:
    """두 위·경도 좌표 간의 직선 거리를 km 단위(소수점 1자리) 문자열로 반환합니다."""
    dist_km = calculate_distance_value(lat1, lng1, lat2, lng2)
    if dist_km < 999999.0:
        return f"{dist_km:.1f}km"
    return ""

@st.cache_data(ttl=None, show_spinner=False)
def geocode_address_kakao(address: str, place_name: str, api_key: str):
    """도로명주소를 위·경도(lat, lng)로 변환하며, 실패 시 상호명 키워드로 보조 검색합니다."""
    clean_addr = str(address).strip()
    headers = {"Authorization": f"KakaoAK {api_key}"}

    if clean_addr and clean_addr != "주소 정보 없음":
        try:
            res = requests.get(
                "https://dapi.kakao.com/v2/local/search/address.json",
                headers=headers,
                params={"query": clean_addr, "size": 1},
                timeout=6
            )
            if res.status_code == 200:
                docs = res.json().get("documents", [])
                if docs:
                    return float(docs[0]["y"]), float(docs[0]["x"])
        except Exception:
            pass

    fallback_query = f"{' '.join(clean_addr.split()[:2])} {str(place_name).strip()}".strip()
    if fallback_query:
        try:
            res = requests.get(
                "https://dapi.kakao.com/v2/local/search/keyword.json",
                headers=headers,
                params={"query": fallback_query, "size": 1},
                timeout=6
            )
            if res.status_code == 200:
                docs = res.json().get("documents", [])
                if docs:
                    return float(docs[0]["y"]), float(docs[0]["x"])
        except Exception:
            pass

    return None, None

# ==========================================
# 5. 외부 통신 0% 보장형 전국 3단계 행정구역 로더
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
# 6. 나만의 정밀 검증 맛집 CSV 로더 & GitHub 자동 저장 함수
# ==========================================
def get_sample_dataframe():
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
            "식당명": "을지OB베어 (샘플)",
            "주력메뉴": "생맥주, 노가리",
            "도로명주소": "서울특별시 중구 충무로9길 12",
            "전화번호": "02-2266-1542",
            "검증근거": "40년 이상 명맥을 이어온 서울 미래유산 지정 노포 골목 대표 업소",
            "카카오맵링크": "https://map.kakao.com/link/search/서울특별시 중구 을지OB베어"
        }
    ]
    return pd.DataFrame(sample_data, columns=REQUIRED_COLS)

def load_verified_restaurants():
    if GITHUB_TOKEN:
        try:
            api_url = f"https://api.github.com/repos/{GITHUB_REPO}/contents/{CSV_FILE_PATH}"
            headers = {
                "Authorization": f"token {GITHUB_TOKEN}",
                "Accept": "application/vnd.github.v3+json"
            }
            res = requests.get(api_url, headers=headers, timeout=8)
            if res.status_code == 200:
                content_b64 = res.json().get("content", "")
                csv_text = base64.b64decode(content_b64).decode("utf-8-sig")
                df = pd.read_csv(io.StringIO(csv_text)).fillna("")
                for col in REQUIRED_COLS:
                    if col not in df.columns:
                        df[col] = ""
                if len(df) > 0:
                    return df[REQUIRED_COLS], False
        except Exception:
            pass

    if os.path.exists(CSV_FILE_PATH):
        for enc in ["utf-8-sig", "utf-8", "cp949"]:
            try:
                df = pd.read_csv(CSV_FILE_PATH, encoding=enc).fillna("")
                for col in REQUIRED_COLS:
                    if col not in df.columns:
                        df[col] = ""
                if len(df) > 0:
                    return df[REQUIRED_COLS], False
            except Exception:
                continue

    return get_sample_dataframe(), True

def append_restaurant_to_github(new_row_dict: dict):
    """GitHub API를 사용해 verified_restaurants.csv에 새 행을 영구 커밋(추가)합니다."""
    if not GITHUB_TOKEN:
        return False, "Streamlit Secrets에 'GITHUB_TOKEN'이 설정되지 않아 자동 저장할 수 없습니다."

    api_url = f"https://api.github.com/repos/{GITHUB_REPO}/contents/{CSV_FILE_PATH}"
    headers = {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json"
    }

    try:
        res = requests.get(api_url, headers=headers, timeout=10)
        sha = None
        existing_rows = []

        if res.status_code == 200:
            file_info = res.json()
            sha = file_info.get("sha")
            raw_text = base64.b64decode(file_info.get("content", "")).decode("utf-8-sig")
            reader = csv.DictReader(io.StringIO(raw_text))
            for r in reader:
                existing_rows.append({col: r.get(col, "") for col in REQUIRED_COLS})
        elif res.status_code != 404:
            return False, f"GitHub 조회 오류 (상태코드: {res.status_code})"

        new_name = new_row_dict.get("식당명", "").strip()
        new_addr = new_row_dict.get("도로명주소", "").strip()
        for r in existing_rows:
            if r.get("식당명", "").strip() == new_name and r.get("도로명주소", "").strip() == new_addr:
                return False, f"'{new_name}' 매장은 이미 검증 맛집 DB에 등록되어 있습니다."

        clean_new_row = {col: str(new_row_dict.get(col, "")).strip() for col in REQUIRED_COLS}
        existing_rows.append(clean_new_row)

        output = io.StringIO()
        writer = csv.writer(output, quoting=csv.QUOTE_NONNUMERIC)
        output.write(",".join(REQUIRED_COLS) + "\n")
        for r in existing_rows:
            writer.writerow([r[col] for col in REQUIRED_COLS])

        updated_csv_bytes = output.getvalue().encode("utf-8-sig")
        encoded_content = base64.b64encode(updated_csv_bytes).decode("utf-8")

        payload = {
            "message": f"Add verified restaurant: {new_name}",
            "content": encoded_content
        }
        if sha:
            payload["sha"] = sha

        put_res = requests.put(api_url, headers=headers, json=payload, timeout=10)
        if put_res.status_code in (200, 201):
            try:
                with open(CSV_FILE_PATH, "wb") as f:
                    f.write(updated_csv_bytes)
            except Exception:
                pass
            return True, f"✅ '{new_name}' 맛집이 내 검증 DB에 영구 저장되었습니다!"
        else:
            return False, f"GitHub 저장 실패 (상태코드: {put_res.status_code}): 토큰의 'repo' 권한을 확인해 주세요."
    except Exception as e:
        return False, f"저장 중 오류가 발생했습니다: {e}"

# ==========================================
# 7. 카카오 로컬 API 호출 함수 (키워드 검색 & GPS 반경 검색)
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

@st.cache_data(ttl=300, show_spinner=False)
def search_kakao_nearby_gps(lat: float, lng: float, radius: int, cat_filter: str, api_key: str):
    """현재 GPS 좌표(lat, lng) 반경 내 음식점/카페를 거리순(distance)으로 조회합니다."""
    url = "https://dapi.kakao.com/v2/local/search/category.json"
    headers = {"Authorization": f"KakaoAK {api_key}"}
    codes = ["FD6", "CE7"] if cat_filter == "음식점 + 카페 전체" else (["CE7"] if cat_filter == "카페만" else ["FD6"])

    combined = []
    seen_ids = set()
    for code in codes:
        params = {
            "category_group_code": code,
            "x": str(lng),
            "y": str(lat),
            "radius": radius,
            "size": 15,
            "sort": "distance"
        }
        res = requests.get(url, headers=headers, params=params, timeout=10)
        if res.status_code == 200:
            for doc in res.json().get("documents", []):
                doc_id = doc.get("id")
                if doc_id not in seen_ids:
                    seen_ids.add(doc_id)
                    combined.append(doc)

    combined.sort(key=lambda item: int(item.get("distance") or 99999))
    return combined

# ==========================================
# 8. 공통 식당 카드 HTML 생성 함수 (GPS 활성 시 도보/대중교통/자가용 길찾기 연동)
# ==========================================
def build_card_html(
    idx,
    name,
    badge_text,
    address,
    phone,
    region_for_search,
    kakao_url="",
    verify_reason="",
    distance_m="",
    user_coords=None,
    dest_coords=None
):
    safe_name = str(name).strip()
    safe_badge = str(badge_text).strip() or "음식점"
    safe_addr = str(address).strip() or "주소 정보 없음"
    safe_phone = str(phone).strip()
    safe_region = str(region_for_search).strip()

    encoded_map_query = urllib.parse.quote(f"{safe_region} {safe_name}".strip())
    encoded_blog_query = urllib.parse.quote(f"{safe_region} {safe_name} 솔직후기".strip())

    final_kakao_url = str(kakao_url).strip() if str(kakao_url).strip() else f"https://map.kakao.com/link/search/{encoded_map_query}"
    naver_map_url = f"https://map.naver.com/p/search/{encoded_map_query}"
    naver_blog_url = f"https://search.naver.com/search.naver?where=blog&query={encoded_blog_query}"

    if safe_phone and safe_phone != "전화번호 미등록":
        clean_tel = safe_phone.replace(" ", "")
        phone_btn_html = f'<a href="tel:{clean_tel}" class="btn-phone">📞 전화걸기 ({safe_phone})</a>'
    else:
        phone_btn_html = ""

    raw_dist = str(distance_m).strip()
    if raw_dist:
        dist_label = raw_dist if raw_dist.endswith(("km", "m")) else f"{raw_dist}m"
        dist_html = f'<span class="card-dist-badge">📏 내 위치에서 {dist_label}</span>'
    else:
        dist_html = ""

    # GPS가 켜져 있고 출발·도착 좌표가 모두 있을 때만 도보/대중교통/자가용 버튼 노출
    route_row_html = ""
    if user_coords and dest_coords and dest_coords[0] is not None and dest_coords[1] is not None:
        try:
            u_lat, u_lng = float(user_coords[0]), float(user_coords[1])
            d_lat, d_lng = float(dest_coords[0]), float(dest_coords[1])
            clean_dest_name = safe_name.replace("/", " ").replace(",", " ")
            enc_from = urllib.parse.quote("내 위치")
            enc_to = urllib.parse.quote(clean_dest_name)

            walk_url = f"https://map.kakao.com/link/by/walk/{enc_from},{u_lat},{u_lng}/{enc_to},{d_lat},{d_lng}"
            traffic_url = f"https://map.kakao.com/link/by/traffic/{enc_from},{u_lat},{u_lng}/{enc_to},{d_lat},{d_lng}"
            car_url = f"https://map.kakao.com/link/by/car/{enc_from},{u_lat},{u_lng}/{enc_to},{d_lat},{d_lng}"

            route_row_html = (
                f'<div class="btn-row">'
                f'  <a href="{walk_url}" target="_blank" class="btn-walk">🚶 도보</a>'
                f'  <a href="{traffic_url}" target="_blank" class="btn-transit">🚇 대중교통</a>'
                f'  <a href="{car_url}" target="_blank" class="btn-car">🚗 자가용</a>'
                f'</div>'
            )
        except Exception:
            route_row_html = ""

    verify_html = f'<div class="verify-box">🏅 <b>검증 포인트:</b> {verify_reason}</div>' if str(verify_reason).strip() else ""

    return (
        f'<div class="restaurant-card">'
        f'  <div>'
        f'    <div class="card-title">{idx}. {safe_name}</div>'
        f'    <div><span class="card-badge">{safe_badge}</span>{dist_html}</div>'
        f'    <div class="card-text">📍 {safe_addr}</div>'
        f'    {verify_html}'
        f'  </div>'
        f'  <div class="action-area">'
        f'    {phone_btn_html}'
        f'    {route_row_html}'
        f'    <div class="btn-row">'
        f'      <a href="{final_kakao_url}" target="_blank" class="btn-kakao">🗺️ 카카오맵</a>'
        f'      <a href="{naver_map_url}" target="_blank" class="btn-naver">🗺️ 네이버지도</a>'
        f'      <a href="{naver_blog_url}" target="_blank" class="btn-blog">📝 블로그 찐후기</a>'
        f'    </div>'
        f'  </div>'
        f'</div>'
    )

# 초기 데이터 로딩
with st.spinner("🚀 데이터베이스를 준비 중입니다..."):
    regions_data = load_korea_districts()
    verified_df, is_sample_db = load_verified_restaurants()

# ==========================================
# 9. 좌측 사이드바 (탭 2 실시간 탐색 컨트롤 & 하단 닫기 버튼)
# ==========================================
with st.sidebar:
    st.markdown("<h3 style='text-align:center; color:#1E3A8A; font-weight:900; margin-bottom:4px;'>🔍 전국 3단계 탐색 설정</h3>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; color:#374151; font-size:0.86rem; margin-bottom:10px;'>각 단계 칸 안에서 위아래로 스크롤해 선택</p>", unsafe_allow_html=True)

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
        st.session_state.pending_register = None
        st.session_state.search_trigger_count += 1

    # 탐색 시작 버튼 바로 아래 사이드바 닫기 버튼
    if st.button("✖️ 탐색창 닫기", use_container_width=True, type="secondary"):
        st.session_state.close_sidebar_count += 1

# 모바일/태블릿 사이드바 자동 닫힘 JavaScript (탐색 시작 시 실행)
if st.session_state.search_trigger_count > 0:
    components.html(
        f"""
        <script>
            // auto_close_trigger: {st.session_state.search_trigger_count}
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

# 수동 '✖️ 탐색창 닫기' 버튼 클릭 시 기기 크기와 무관하게 즉시 닫힘 실행
if st.session_state.close_sidebar_count > 0:
    components.html(
        f"""
        <script>
            // manual_close_trigger: {st.session_state.close_sidebar_count}
            setTimeout(function() {{
                const doc = window.parent.document;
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
            }}, 80);
        </script>
        """,
        height=0,
        width=0
    )

# ==========================================
# 10. 메인 화면 헤더 및 상단 2개 탭(Tab) 하이브리드 구조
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
# [탭 1] 나만의 정밀 검증 맛집 (GPS 현장 원터치 등록 + 직접 등록 + 거리(km)·길찾기)
# ------------------------------------------
with tab1:
    if not GITHUB_TOKEN:
        st.markdown(
            "<div style='background-color:#FFF7ED; border:1px solid #FDBA74; color:#9A3412; "
            "padding:10px 14px; border-radius:8px; font-size:0.9rem; font-weight:700; margin-bottom:12px;'>"
            "💡 Streamlit Secrets에 <code>GITHUB_TOKEN</code>을 추가하면 앱 화면에서 바로 새 맛집을 영구 저장할 수 있습니다."
            "</div>",
            unsafe_allow_html=True
        )

    # GPS 현재 위치 기반 현장 원터치 맛집 등록 (탐색 반경 5단계: 50m ~ 1km)
    with st.expander("📡 현재 위치(GPS) 주변 식당 찾아서 바로 맛집 등록하기", expanded=st.session_state.gps_active):
        g_col1, g_col2, g_col3 = st.columns([1, 1, 1.2])
        with g_col1:
            radius_options = [
                "100m 이내 (바로 옆)",
                "50m 이내 (초근접)",
                "300m 이내 (도보 5분)",
                "500m 이내 (도보 8분)",
                "1km 이내 (도보 15분)"
            ]
            gps_radius_label = st.selectbox("탐색 반경", radius_options, key="gps_rad")
            radius_map = {
                "50m 이내 (초근접)": 50,
                "100m 이내 (바로 옆)": 100,
                "300m 이내 (도보 5분)": 300,
                "500m 이내 (도보 8분)": 500,
                "1km 이내 (도보 15분)": 1000
            }
            selected_radius = radius_map.get(gps_radius_label, 100)
            radius_disp_text = "1km(1,000m)" if selected_radius == 1000 else f"{selected_radius}m"
        with g_col2:
            gps_cat_filter = st.selectbox("업종 선택", ["음식점 + 카페 전체", "음식점만", "카페만"], key="gps_cat")
        with g_col3:
            gps_name_filter = st.text_input("식당명 좁히기 (선택)", placeholder="예: 순대국, 김밥 (비우면 전체)", key="gps_kw")

        if st.button("📍 내 현재 GPS 위치로 주변 식당 불러오기", use_container_width=True, type="primary", key="btn_fetch_gps"):
            st.session_state.gps_active = True
            st.session_state.gps_pending_register = None

        if st.session_state.gps_active:
            loc_data = get_geolocation(component_key="user_gps_locator")
            if loc_data and isinstance(loc_data, dict) and "coords" in loc_data:
                lat = float(loc_data["coords"]["latitude"])
                lng = float(loc_data["coords"]["longitude"])

                if st.session_state.gps_pending_register:
                    greg = st.session_state.gps_pending_register
                    st.markdown(
                        f"<div style='background-color:#EFF6FF; border:2px solid #1E3A8A; padding:14px; border-radius:10px; margin:10px 0;'>"
                        f"<h4 style='color:#1E3A8A; margin:0 0 4px 0;'>⭐ '{greg['식당명']}' 현장 등록 확인</h4>"
                        f"<p style='color:#374151; font-size:0.9rem; margin:0;'>"
                        f"지역: <b>{greg['시도']} {greg['시군구']} {greg['읍면동']}</b> | 주소: {greg['도로명주소']}"
                        f"</p></div>",
                        unsafe_allow_html=True
                    )
                    with st.form("gps_confirm_form"):
                        gc1, gc2 = st.columns([1, 2])
                        with gc1:
                            g_menu = st.text_input("주력메뉴", value=greg["주력메뉴"])
                        with gc2:
                            g_reason = st.text_input("한 줄 검증 메모", placeholder="예: 우연히 들렀는데 국물 진하고 사장님 친절함")

                        gb1, gb2 = st.columns(2)
                        with gb1:
                            g_save = st.form_submit_button("💾 내 검증 맛집 DB에 즉시 저장", use_container_width=True, type="primary")
                        with gb2:
                            g_cancel = st.form_submit_button("취소", use_container_width=True)

                        if g_save:
                            greg["주력메뉴"] = g_menu
                            greg["검증근거"] = g_reason if g_reason.strip() else "현장 방문 후 GPS 위치 기반 직접 등록"
                            ok, msg = append_restaurant_to_github(greg)
                            if ok:
                                st.session_state.gps_pending_register = None
                                st.session_state.gps_active = False
                                st.success(msg)
                                st.rerun()
                            else:
                                st.error(msg)
                        if g_cancel:
                            st.session_state.gps_pending_register = None
                            st.rerun()

                nearby_places = search_kakao_nearby_gps(lat, lng, selected_radius, gps_cat_filter, KAKAO_API_KEY)
                if gps_name_filter.strip():
                    f_kw = gps_name_filter.strip().lower()
                    nearby_places = [
                        p for p in nearby_places
                        if f_kw in p.get("place_name", "").lower() or f_kw in p.get("category_name", "").lower()
                    ]

                if nearby_places:
                    st.markdown(
                        f"<div style='background-color:#EFF6FF; border:1px solid #BFDBFE; color:#1E3A8A; "
                        f"padding:10px 14px; border-radius:8px; font-weight:800; margin:10px 0;'>"
                        f"📡 현재 위치 반경 <b>{radius_disp_text}</b> 내 식당 <b>{len(nearby_places)}곳</b>을 거리순으로 찾았습니다."
                        f"</div>",
                        unsafe_allow_html=True
                    )
                    for row_start in range(0, len(nearby_places), 2):
                        g_cols = st.columns(2)
                        for col_offset in range(2):
                            idx = row_start + col_offset
                            if idx >= len(nearby_places):
                                break
                            p = nearby_places[idx]
                            p_name = p.get("place_name", "상호명 없음")
                            road_addr = p.get("road_address_name") or ""
                            jibun_addr = p.get("address_name") or ""
                            disp_addr = road_addr if road_addr else jibun_addr
                            phone = p.get("phone") or ""
                            dist_m = p.get("distance") or ""
                            cat_short = p.get("category_name", "").split(">")[-1].strip() or "음식점"
                            p_url = p.get("place_url", "")

                            dest_coords = None
                            try:
                                if p.get("y") and p.get("x"):
                                    dest_coords = (float(p.get("y")), float(p.get("x")))
                            except (TypeError, ValueError):
                                dest_coords = None

                            parsed_sido, parsed_sigungu, parsed_dong = parse_kakao_address_parts(road_addr, jibun_addr)
                            region_search = f"{parsed_sigungu}".strip()

                            with g_cols[col_offset]:
                                st.markdown(
                                    build_card_html(
                                        idx=idx + 1,
                                        name=p_name,
                                        badge_text=cat_short,
                                        address=disp_addr,
                                        phone=phone if phone else "전화번호 미등록",
                                        region_for_search=region_search,
                                        kakao_url=p_url,
                                        verify_reason="",
                                        distance_m=dist_m,
                                        user_coords=(lat, lng),
                                        dest_coords=dest_coords
                                    ),
                                    unsafe_allow_html=True
                                )
                                if st.button(f"⭐ '{p_name}' ({dist_m}m) 바로 등록", key=f"gps_reg_{idx}_{p.get('id')}", use_container_width=True):
                                    st.session_state.gps_pending_register = {
                                        "시도": parsed_sido,
                                        "시군구": parsed_sigungu,
                                        "읍면동": parsed_dong,
                                        "식당명": p_name,
                                        "주력메뉴": cat_short,
                                        "도로명주소": disp_addr,
                                        "전화번호": phone,
                                        "검증근거": "",
                                        "카카오맵링크": p_url
                                    }
                                    st.rerun()
                                st.write("")
                else:
                    st.warning(f"현재 위치 반경 {radius_disp_text} 내에 조건에 맞는 식당이 없습니다. 반경을 '1km 이내'로 넓혀서 다시 시도해 보세요.")
            else:
                st.info("📡 스마트폰/태블릿 브라우저 상단에 뜨는 **'위치 권한 허용'**을 눌러주시면 주변 식당을 즉시 불러옵니다.")

    # 직접 새 맛집 수동 입력 폼
    with st.expander("➕ 새 검증 맛집 수동으로 직접 입력하기", expanded=False):
        with st.form("manual_add_form", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            with c1:
                m_sido = st.text_input("시·도 (필수)", value="서울특별시", placeholder="예: 서울특별시, 경기도")
            with c2:
                m_sigungu = st.text_input("시·군·구 (필수)", placeholder="예: 금천구, 수원시 팔달구")
            with c3:
                m_dong = st.text_input("읍·면·동 (필수)", placeholder="예: 독산동, 행궁동")

            c4, c5, c6 = st.columns([1.2, 1, 1])
            with c4:
                m_name = st.text_input("식당명 (필수)", placeholder="예: 진주순대국")
            with c5:
                m_menu = st.text_input("주력메뉴 (필수)", placeholder="예: 순대국, 머리고기")
            with c6:
                m_phone = st.text_input("전화번호 (선택)", placeholder="예: 02-855-1234")

            m_addr = st.text_input("도로명주소 (필수)", placeholder="예: 서울특별시 금천구 시흥대로 399")
            m_reason = st.text_input("검증근거 / 나만의 메모 (필수)", placeholder="예: 잡내 없는 진한 국물, 현지인 단골 맛집")

            submitted = st.form_submit_button("💾 내 검증 맛집 DB에 저장하기", use_container_width=True, type="primary")
            if submitted:
                if not (m_sido.strip() and m_sigungu.strip() and m_name.strip() and m_addr.strip()):
                    st.warning("⚠️ 시·도, 시·군·구, 식당명, 도로명주소는 필수 입력 항목입니다.")
                else:
                    ok, msg = append_restaurant_to_github({
                        "시도": m_sido,
                        "시군구": m_sigungu,
                        "읍면동": m_dong,
                        "식당명": m_name,
                        "주력메뉴": m_menu,
                        "도로명주소": m_addr,
                        "전화번호": m_phone,
                        "검증근거": m_reason,
                        "카카오맵링크": ""
                    })
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

    st.write("---")

    # 내 위치 기준 거리(km) 및 도보/대중교통/자가용 길찾기 켜기·끄기 컨트롤
    gps_bar_col1, gps_bar_col2 = st.columns([1.4, 2.6])
    with gps_bar_col1:
        if not st.session_state.db_gps_active:
            if st.button("📍 내 위치에서 거리(km) 보기", use_container_width=True, type="secondary", key="btn_db_gps_on"):
                st.session_state.db_gps_active = True
                st.rerun()
        else:
            if st.button("✖️ 거리(km) 표시 끄기", use_container_width=True, type="secondary", key="btn_db_gps_off"):
                st.session_state.db_gps_active = False
                st.session_state.user_coords = None
                st.rerun()

    with gps_bar_col2:
        if st.session_state.db_gps_active:
            db_loc = get_geolocation(component_key="db_distance_locator")
            if db_loc and isinstance(db_loc, dict) and "coords" in db_loc:
                st.session_state.user_coords = (
                    float(db_loc["coords"]["latitude"]),
                    float(db_loc["coords"]["longitude"])
                )
            if st.session_state.user_coords:
                st.markdown(
                    "<div style='padding:8px 12px; background-color:#ECFDF5; border:1px solid #6EE7B7; "
                    "border-radius:8px; color:#065F46; font-size:0.9rem; font-weight:700;'>"
                    "✅ 현재 GPS 위치 기준 직선 거리(km)와 <b>도보·대중교통·자가용</b> 길찾기 버튼을 표시합니다."
                    "</div>",
                    unsafe_allow_html=True
                )
            else:
                st.info("📡 브라우저 상단의 '위치 권한 허용'을 눌러주시면 거리와 길찾기 버튼이 표시됩니다.")

    # 상단 즉시 필터링 컨트롤 (기존 검증 맛집 DB 조회)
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
        user_coords = st.session_state.user_coords if st.session_state.db_gps_active else None

        for idx, (_, row) in enumerate(filtered_db.iterrows(), start=1):
            region_str = f"{row['시도']} {row['시군구']}".strip()
            dist_km_str = ""
            dest_coords = None
            if user_coords:
                t_lat, t_lng = geocode_address_kakao(row["도로명주소"], row["식당명"], KAKAO_API_KEY)
                if t_lat is not None and t_lng is not None:
                    dest_coords = (t_lat, t_lng)
                    dist_km_str = calculate_distance_km(user_coords[0], user_coords[1], t_lat, t_lng)

            cards_html += build_card_html(
                idx=idx,
                name=row["식당명"],
                badge_text=f"주력메뉴: {row['주력메뉴']}" if str(row["주력메뉴"]).strip() else "검증 맛집",
                address=row["도로명주소"],
                phone=row["전화번호"],
                region_for_search=region_str,
                kakao_url=row["카카오맵링크"],
                verify_reason=row["검증근거"],
                distance_m=dist_km_str,
                user_coords=user_coords,
                dest_coords=dest_coords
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
# [탭 2] 전국 실시간 3단계 탐색기 (원클릭 내 맛집 DB 등록 + GPS 거리순 정렬·길찾기)
# ------------------------------------------
with tab2:
    # 탭 1과 연동되는 내 위치 기준 거리(km) 표시 및 가까운 순 정렬·길찾기 토글
    t2_gps_col1, t2_gps_col2 = st.columns([1.4, 2.6])
    with t2_gps_col1:
        if not st.session_state.db_gps_active:
            if st.button("📍 내 위치에서 거리(km) 보기", use_container_width=True, type="secondary", key="btn_tab2_gps_on"):
                st.session_state.db_gps_active = True
                st.rerun()
        else:
            if st.button("✖️ 거리(km) 표시 끄기", use_container_width=True, type="secondary", key="btn_tab2_gps_off"):
                st.session_state.db_gps_active = False
                st.session_state.user_coords = None
                st.rerun()

    with t2_gps_col2:
        if st.session_state.db_gps_active:
            t2_loc = get_geolocation(component_key="tab2_distance_locator")
            if t2_loc and isinstance(t2_loc, dict) and "coords" in t2_loc:
                st.session_state.user_coords = (
                    float(t2_loc["coords"]["latitude"]),
                    float(t2_loc["coords"]["longitude"])
                )
            if st.session_state.user_coords:
                st.markdown(
                    "<div style='padding:8px 12px; background-color:#ECFDF5; border:1px solid #6EE7B7; "
                    "border-radius:8px; color:#065F46; font-size:0.9rem; font-weight:700;'>"
                    "✅ 현재 GPS 위치 기준 <b>가까운 거리순(km)</b> 정렬과 <b>도보·대중교통·자가용</b> 길찾기 버튼을 표시합니다."
                    "</div>",
                    unsafe_allow_html=True
                )
            else:
                st.info("📡 브라우저 상단의 '위치 권한 허용'을 눌러주시면 거리순 정렬과 길찾기 버튼이 표시됩니다.")

    if st.session_state.pending_register:
        reg = st.session_state.pending_register
        st.markdown(
            f"<div style='background-color:#EFF6FF; border:2px solid #1E3A8A; padding:16px; border-radius:12px; margin-bottom:16px;'>"
            f"<h4 style='color:#1E3A8A; margin:0 0 6px 0;'>⭐ '{reg['식당명']}' 내 검증 맛집 DB 등록</h4>"
            f"<p style='color:#374151; font-size:0.92rem; margin:0;'>📍 {reg['도로명주소']} | 📞 {reg['전화번호'] or '번호없음'}</p>"
            f"</div>",
            unsafe_allow_html=True
        )
        with st.form("quick_register_form"):
            q_col1, q_col2 = st.columns([1, 2])
            with q_col1:
                q_menu = st.text_input("주력메뉴", value=reg["주력메뉴"])
            with q_col2:
                q_reason = st.text_input("검증근거 / 한 줄 메모", placeholder="예: 블로그 솔직후기 검증 완료, 국물 깔끔함")

            b_col1, b_col2 = st.columns(2)
            with b_col1:
                confirm_save = st.form_submit_button("💾 확인 및 DB 영구 저장", use_container_width=True, type="primary")
            with b_col2:
                cancel_save = st.form_submit_button("취소", use_container_width=True)

            if confirm_save:
                reg["주력메뉴"] = q_menu
                reg["검증근거"] = q_reason if q_reason.strip() else "실시간 탐색 후 검증 등록"
                ok, msg = append_restaurant_to_github(reg)
                if ok:
                    st.session_state.pending_register = None
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
            if cancel_save:
                st.session_state.pending_register = None
                st.rerun()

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
                        user_coords = st.session_state.user_coords if st.session_state.db_gps_active else None
                        enriched_places = []

                        for p in places:
                            item = dict(p)
                            dist_val = 999999.0
                            dist_label = ""
                            dest_coords = None
                            if user_coords:
                                try:
                                    p_lat = float(item.get("y"))
                                    p_lng = float(item.get("x"))
                                    dest_coords = (p_lat, p_lng)
                                    dist_val = calculate_distance_value(user_coords[0], user_coords[1], p_lat, p_lng)
                                    if dist_val < 999999.0:
                                        dist_label = f"{dist_val:.1f}km"
                                except (TypeError, ValueError):
                                    pass
                            item["_dist_val"] = dist_val
                            item["_dist_label"] = dist_label
                            item["_dest_coords"] = dest_coords
                            enriched_places.append(item)

                        # GPS가 활성화되어 좌표가 확보된 경우 가까운 거리순 자동 재정렬
                        if user_coords:
                            enriched_places.sort(key=lambda x: x["_dist_val"])

                        sort_notice = " (현재 위치 가까운 순 정렬)" if user_coords else ""
                        st.markdown(
                            f"<div style='background-color:#EFF6FF; border:1px solid #BFDBFE; color:#1E3A8A; "
                            f"padding:11px 16px; border-radius:10px; font-weight:800; margin-bottom:14px;'>"
                            f"✅ <b>{location_title}</b> 내 조건을 만족하는 <b>{len(enriched_places)}개</b>의 실제 장소를 찾았습니다{sort_notice}. "
                            f"마음에 드는 곳은 카드 아래 <b>[⭐ 내 맛집 DB에 추가]</b> 버튼을 눌러 바로 저장하세요."
                            f"</div>",
                            unsafe_allow_html=True
                        )

                        for row_start in range(0, len(enriched_places), 2):
                            cols = st.columns(2)
                            for col_offset in range(2):
                                i = row_start + col_offset
                                if i >= len(enriched_places):
                                    break
                                p = enriched_places[i]
                                address = p.get("road_address_name") or p.get("address_name") or "주소 정보 없음"
                                phone = p.get("phone") or ""
                                place_name = p.get("place_name", "상호명 없음")
                                category_name = p.get("category_name", "").split(">")[-1].strip() or "음식점"
                                place_url = p.get("place_url", "")

                                extracted_dong = p_dong if p_dong != "전체" else ""
                                if not extracted_dong:
                                    jibun_parts = p.get("address_name", "").split()
                                    for part in jibun_parts:
                                        if part.endswith(("동", "읍", "면", "가")):
                                            extracted_dong = part
                                            break

                                with cols[col_offset]:
                                    card_html = build_card_html(
                                        idx=i + 1,
                                        name=place_name,
                                        badge_text=category_name,
                                        address=address,
                                        phone=phone if phone else "전화번호 미등록",
                                        region_for_search=p_sigungu,
                                        kakao_url=place_url,
                                        verify_reason="",
                                        distance_m=p.get("_dist_label", ""),
                                        user_coords=user_coords,
                                        dest_coords=p.get("_dest_coords")
                                    )
                                    st.markdown(card_html, unsafe_allow_html=True)

                                    if st.button(f"⭐ '{place_name}' 내 맛집 DB에 추가", key=f"add_btn_{i}_{place_name}", use_container_width=True):
                                        st.session_state.pending_register = {
                                            "시도": p_sido,
                                            "시군구": p_sigungu,
                                            "읍면동": extracted_dong,
                                            "식당명": place_name,
                                            "주력메뉴": category_name,
                                            "도로명주소": address,
                                            "전화번호": phone,
                                            "검증근거": "",
                                            "카카오맵링크": place_url
                                        }
                                        st.rerun()
                                    st.write("")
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
            "<span style='font-size:0.92rem; color:#6B7280;'>※ 모바일/태블릿에서는 탐색 시작 버튼을 누르거나 하단의 [✖️ 탐색창 닫기]를 누르면 탐색창이 즉시 닫힙니다.</span>"
            "</div>",
            unsafe_allow_html=True
        )
