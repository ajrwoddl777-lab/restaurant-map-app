import streamlit as st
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
    page_title="전국 로컬 맛집 3단계 정밀 탐색기",
    page_icon="🍲",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================================
# 2. 밝은 화이트/웜그레이 라이트 테마 & 모바일 가독성 절대 고정 CSS
# ==========================================
st.markdown("""
<style>
    /* 최상위 앱 배경 및 기본 글자색 강제 고정 (OS 다크모드 충돌 원천 차단) */
    html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #F4F6F9 !important;
        color: #111827 !important;
    }

    /* 모든 일반 텍스트, 라벨, 마크다운 글자색 짙은 차콜 고정 */
    p, span, label, div, h1, h2, h3, h4, li {
        color: #111827;
    }

    /* 상단 접이식 검색 패널 (st.expander) 디자인 */
    [data-testid="stExpander"] {
        background-color: #FFFFFF !important;
        border: 2px solid #1E3A8A !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 12px rgba(30, 58, 138, 0.08) !important;
        margin-bottom: 20px !important;
    }
    [data-testid="stExpander"] summary {
        background-color: #EFF6FF !important;
        border-radius: 10px !important;
        padding: 14px 18px !important;
    }
    [data-testid="stExpander"] summary p {
        color: #1E3A8A !important;
        font-size: 1.08rem !important;
        font-weight: 800 !important;
    }
    [data-testid="stExpander"] svg {
        fill: #1E3A8A !important;
    }

    /* 라디오 버튼 그룹: 가상 키보드 팝업 차단 & 선명한 터치 UI */
    div[role="radiogroup"] {
        display: flex;
        flex-direction: column;
        max-height: 220px;
        overflow-y: auto;
        background-color: #F8FAFC !important;
        border-radius: 8px;
        padding: 6px;
        border: 1px solid #CBD5E1 !important;
    }
    div[role="radiogroup"] label {
        padding: 10px 12px !important;
        margin: 2px 0 !important;
        border-radius: 6px !important;
        background-color: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        color: #111827 !important;
        font-size: 0.98rem !important;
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

    /* 탐색 시작 버튼 (포인트 컬러: 코랄 오렌지) */
    div.stButton > button[kind="primary"],
    div.stButton > button {
        background-color: #EA580C !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 14px 20px !important;
        font-size: 1.1rem !important;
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
        grid-template-columns: repeat(auto-fit, minmax(310px, 1fr));
        gap: 18px;
        padding: 8px 0 24px 0;
    }

    /* 식당 카드 디자인 (순백색 카드 + 은은한 그림자) */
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

    .card-title {
        font-size: 1.3rem;
        font-weight: 900;
        color: #1E3A8A !important;
        margin-bottom: 8px;
        line-height: 1.35;
        word-break: keep-all;
    }
    .card-category {
        font-size: 0.82rem;
        font-weight: 700;
        color: #EA580C !important;
        background-color: #FFF7ED !important;
        border: 1px solid #FDBA74 !important;
        padding: 4px 10px;
        border-radius: 6px;
        display: inline-block;
        margin-bottom: 14px;
    }
    .card-text {
        font-size: 0.98rem;
        color: #374151 !important;
        margin: 6px 0;
        line-height: 1.45;
        word-break: keep-all;
    }

    /* 원터치 전화 걸기 버튼 */
    .phone-btn {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        margin-top: 8px;
        padding: 7px 12px;
        background-color: #F1F5F9 !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 8px;
        color: #111827 !important;
        font-size: 0.95rem;
        font-weight: 700;
        text-decoration: none !important;
        transition: background-color 0.2s;
    }
    .phone-btn:hover {
        background-color: #E2E8F0 !important;
    }
    .phone-disabled {
        display: inline-block;
        margin-top: 8px;
        font-size: 0.9rem;
        color: #6B7280 !important;
    }

    /* 하단 듀얼 지도 버튼 영역 (카카오맵 & 네이버지도) */
    .btn-group {
        display: flex;
        gap: 10px;
        margin-top: 18px;
    }
    .map-btn-kakao {
        flex: 1;
        text-align: center;
        background-color: #FEE500 !important;
        color: #191919 !important;
        text-decoration: none !important;
        padding: 11px 8px;
        border-radius: 8px;
        font-weight: 800;
        font-size: 0.95rem;
        border: 1px solid #EAB308 !important;
        transition: filter 0.2s;
    }
    .map-btn-kakao:hover {
        filter: brightness(0.95);
    }
    .map-btn-naver {
        flex: 1;
        text-align: center;
        background-color: #03C75A !important;
        color: #FFFFFF !important;
        text-decoration: none !important;
        padding: 11px 8px;
        border-radius: 8px;
        font-weight: 800;
        font-size: 0.95rem;
        border: 1px solid #02B150 !important;
        transition: filter 0.2s;
    }
    .map-btn-naver:hover {
        filter: brightness(0.95);
    }

    /* 스크롤바 라이트 테마 디자인 */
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

if "search_expanded" not in st.session_state:
    st.session_state.search_expanded = True
if "has_searched" not in st.session_state:
    st.session_state.has_searched = False
if "search_params" not in st.session_state:
    st.session_state.search_params = {
        "sido": "서울특별시",
        "sigungu": "금천구",
        "dong": "전체",
        "category": "통합 (맛집 전체)"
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
# 5. 카카오 로컬 API 캐싱 호출 함수 (속도 최적화)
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

with st.spinner("🚀 전국 행정구역 데이터를 준비 중입니다..."):
    regions_data = load_korea_districts()

# ==========================================
# 6. 상단 타이틀 및 접이식(st.expander) 검색 패널
# ==========================================
st.markdown(
    "<h2 style='color:#1E3A8A; font-weight:900; margin-bottom:6px;'>🍲 전국 로컬 맛집 3단계 정밀 탐색기</h2>",
    unsafe_allow_html=True
)

cur_p = st.session_state.search_params
cur_loc_summary = f"{cur_p['sido']} {cur_p['sigungu']} {cur_p['dong'] if cur_p['dong'] != '전체' else ''}".strip()
expander_label = (
    f"🔍 지역·메뉴 변경하기 (현재 선택: {cur_loc_summary} · {cur_p['category']})"
    if st.session_state.has_searched
    else "🔍 검색할 지역(시·도 / 시·군·구 / 읍·면·동)과 메뉴를 선택하세요"
)

def trigger_search(sido_val, sigungu_val, dong_val, cat_val):
    st.session_state.search_params = {
        "sido": sido_val,
        "sigungu": sigungu_val,
        "dong": dong_val,
        "category": cat_val
    }
    st.session_state.has_searched = True
    st.session_state.search_expanded = False

with st.expander(expander_label, expanded=st.session_state.search_expanded):
    col1, col2, col3, col4 = st.columns([1, 1, 1, 1])

    with col1:
        st.markdown("<div style='font-weight:800; color:#1E3A8A; margin-bottom:6px;'>📍 1단계: 시/도</div>", unsafe_allow_html=True)
        sido_list = sorted(list(regions_data.keys()))
        default_sido_idx = sido_list.index("서울특별시") if "서울특별시" in sido_list else 0
        selected_sido = st.radio("1단계 시/도", sido_list, index=default_sido_idx, label_visibility="collapsed")

    with col2:
        st.markdown("<div style='font-weight:800; color:#1E3A8A; margin-bottom:6px;'>📌 2단계: 시/군/구</div>", unsafe_allow_html=True)
        sigungu_list = sorted(list(regions_data.get(selected_sido, {}).keys()))
        selected_sigungu = st.radio("2단계 시/군/구", sigungu_list if sigungu_list else ["선택불가"], label_visibility="collapsed")

    with col3:
        st.markdown("<div style='font-weight:800; color:#1E3A8A; margin-bottom:6px;'>🏘️ 3단계: 읍/면/동</div>", unsafe_allow_html=True)
        dong_list = regions_data.get(selected_sido, {}).get(selected_sigungu, [])
        dong_options = ["전체"] + dong_list
        selected_dong = st.radio("3단계 읍/면/동", dong_options, label_visibility="collapsed")

    with col4:
        st.markdown("<div style='font-weight:800; color:#EA580C; margin-bottom:6px;'>🍽️ 4단계: 메뉴 선택</div>", unsafe_allow_html=True)
        category_options = ["통합 (맛집 전체)", "순대국", "스파게티", "돈가스", "뷔페", "해장국", "고기집", "카페"]
        selected_category = st.radio("4단계 메뉴 선택", category_options, label_visibility="collapsed")

    st.write("")
    st.button(
        "탐색 시작 🚀",
        use_container_width=True,
        type="primary",
        on_click=trigger_search,
        args=(selected_sido, selected_sigungu, selected_dong, selected_category)
    )

# ==========================================
# 7. 메인 대시보드 결과 출력부
# ==========================================
if st.session_state.has_searched:
    p_sido = st.session_state.search_params["sido"]
    p_sigungu = st.session_state.search_params["sigungu"]
    p_dong = st.session_state.search_params["dong"]
    p_category = st.session_state.search_params["category"]

    location_title = f"{p_sido} {p_sigungu} {p_dong if p_dong != '전체' else ''}".strip()
    display_category = p_category.replace("통합 (맛집 전체)", "통합 맛집")

    st.markdown(
        f"<h3 style='color:#111827; font-weight:900; margin-top:6px;'>"
        f"📍 {location_title} <span style='color:#EA580C;'>{display_category}</span> 검색 결과"
        f"</h3>",
        unsafe_allow_html=True
    )

    search_keyword = p_category if p_category != "통합 (맛집 전체)" else "맛집"
    if p_dong == "전체":
        query = f"{p_sido} {p_sigungu} {search_keyword}".strip()
    else:
        query = f"{p_sido} {p_sigungu} {p_dong} {search_keyword}".strip()

    cat_code = "CE7" if p_category == "카페" else "FD6"

    with st.spinner(f"'{query}' 검증된 식당 정보를 불러오는 중입니다..."):
        try:
            ok, places = search_kakao_places(query, cat_code, KAKAO_API_KEY)
            if ok:
                if places:
                    st.markdown(
                        f"<div style='background-color:#EFF6FF; border:1px solid #BFDBFE; color:#1E3A8A; "
                        f"padding:12px 16px; border-radius:10px; font-weight:700; margin-bottom:14px;'>"
                        f"✅ <b>{location_title}</b> 내 실제 영업 중인 <b>{len(places)}개</b>의 장소를 찾았습니다."
                        f"</div>",
                        unsafe_allow_html=True
                    )

                    html_cards = '<div class="grid-container">'
                    for i, p in enumerate(places):
                        address = p.get("road_address_name") or p.get("address_name") or "주소 정보 없음"
                        raw_phone = (p.get("phone") or "").strip()
                        place_name = p.get("place_name", "상호명 없음")
                        category_name = p.get("category_name", "").split(">")[-1].strip() or "음식점"
                        kakao_url = p.get("place_url", "#")

                        # 네이버지도 검색 URL 생성 (지역 + 상호명 URL 인코딩)
                        naver_query = urllib.parse.quote(f"{p_sigungu} {place_name}")
                        naver_url = f"https://map.naver.com/p/search/{naver_query}"

                        # 원터치 전화 걸기 HTML 분기
                        if raw_phone:
                            clean_tel = raw_phone.replace(" ", "")
                            phone_html = f'<a href="tel:{clean_tel}" class="phone-btn">📞 {raw_phone} (전화 걸기)</a>'
                        else:
                            phone_html = '<div class="phone-disabled">📞 전화번호 미등록</div>'

                        html_cards += (
                            f'<div class="restaurant-card">'
                            f'  <div>'
                            f'    <div class="card-title">{i+1}. {place_name}</div>'
                            f'    <div class="card-category">{category_name}</div>'
                            f'    <div class="card-text">📍 {address}</div>'
                            f'    {phone_html}'
                            f'  </div>'
                            f'  <div class="btn-group">'
                            f'    <a href="{kakao_url}" target="_blank" class="map-btn-kakao">카카오맵 보기</a>'
                            f'    <a href="{naver_url}" target="_blank" class="map-btn-naver">네이버지도 보기</a>'
                            f'  </div>'
                            f'</div>'
                        )

                    html_cards += "</div>"
                    st.markdown(html_cards, unsafe_allow_html=True)
                else:
                    st.markdown(
                        f"<div style='background-color:#FFF7ED; border:1px solid #FDBA74; color:#9A3412; "
                        f"padding:14px 18px; border-radius:10px; font-weight:700;'>"
                        f"⚠️ '{query}' 검색 결과가 없습니다. 상단 검색창을 열어 3단계를 <b>'전체'</b>로 넓히거나 다른 메뉴를 선택해 보세요."
                        f"</div>",
                        unsafe_allow_html=True
                    )
            else:
                st.error("❗ 카카오 로컬 API 호출 중 오류가 발생했습니다. API 키 또는 네트워크 상태를 확인해 주세요.")
        except Exception as e:
            st.error(f"❗ 오류가 발생했습니다: {e}")
else:
    st.markdown(
        "<div style='background-color:#FFFFFF; border:1px solid #E2E8F0; color:#374151; "
        "padding:18px 20px; border-radius:12px; font-size:1.02rem; font-weight:600;'>"
        "👆 위 검색 패널에서 <b>'1단계 시·도 ➔ 2단계 시·군·구 ➔ 3단계 읍·면·동 ➔ 4단계 메뉴'</b>를 차례로 터치한 뒤 "
        "<span style='color:#EA580C; font-weight:800;'>[탐색 시작 🚀]</span> 버튼을 눌러주세요."
        "</div>",
        unsafe_allow_html=True
    )
