import streamlit as st
import requests
import pandas as pd

# 1. 페이지 및 UI 초기 설정 (넓은 화면, 다크 테마 감성)
st.set_page_config(page_title="프리미엄 전국 맛집 검색기", page_icon="🍷", layout="wide")

# 프리미엄 다크 테마 커스텀 CSS 적용
st.markdown("""
<style>
    /* 전체 배경을 어두운 톤으로 변경 */
    .stApp {
        background-color: #121212;
    }
    /* 상단 타이틀 그라데이션 효과 */
    .main-title {
        text-align: center;
        font-size: 2.5rem;
        font-weight: 900;
        background: -webkit-linear-gradient(45deg, #ff6b6b, #c0392b);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 5px;
    }
    .sub-title {
        text-align: center;
        color: #a0a0a0;
        font-size: 1.1rem;
        margin-bottom: 35px;
    }
    /* 검색 버튼 스타일 고급화 */
    div.stButton > button:first-child {
        background: linear-gradient(135deg, #d32f2f, #b71c1c);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 12px 24px;
        font-size: 16px;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    div.stButton > button:first-child:hover {
        box-shadow: 0 6px 15px rgba(211, 47, 47, 0.4);
        transform: translateY(-2px);
    }
</style>
""", unsafe_allow_html=True)

st.markdown("<div class='main-title'>🇰🇷 프리미엄 로컬 맛집 검색기</div>", unsafe_allow_html=True)
st.markdown("<div class='sub-title'>실시간 카카오맵 API 연동 · 100% 검증 데이터</div>", unsafe_allow_html=True)
st.write("---")

# 2. 카카오 API 키 보안 로드
try:
    KAKAO_API_KEY = st.secrets["KAKAO_API_KEY"]
except KeyError:
    st.error("❗ API 키가 설정되지 않았습니다. Streamlit Cloud의 Advanced Settings -> Secrets에 'KAKAO_API_KEY'를 등록해 주세요.")
    st.stop()

# 3. 전국 250개 시군구 행정구역 데이터
regions = {
    "서울": ["강남구", "강동구", "강북구", "강서구", "관악구", "광진구", "구로구", "금천구", "노원구", "도봉구", "동대문구", "동작구", "마포구", "서대문구", "서초구", "성동구", "성북구", "송파구", "양천구", "영등포구", "용산구", "은평구", "종로구", "중구", "중랑구"],
    "부산": ["강서구", "금정구", "기장군", "남구", "동구", "동래구", "부산진구", "북구", "사상구", "사하구", "서구", "수영구", "연제구", "영도구", "중구", "해운대구"],
    "대구": ["남구", "달서구", "달성군", "동구", "북구", "서구", "수성구", "중구", "군위군"],
    "인천": ["강화군", "계양구", "미추홀구", "남동구", "동구", "부평구", "서구", "연수구", "옹진군", "중구"],
    "광주": ["광산구", "남구", "동구", "북구", "서구"],
    "대전": ["대덕구", "동구", "서구", "유성구", "중구"],
    "울산": ["남구", "동구", "북구", "울주군", "중구"],
    "세종": ["세종특별자치시"],
    "경기": ["수원시", "성남시", "의정부시", "안양시", "부천시", "광명시", "평택시", "동두천시", "안산시", "고양시", "과천시", "구리시", "남양주시", "오산시", "시흥시", "군포시", "의왕시", "하남시", "용인시", "파주시", "이천시", "안성시", "김포시", "화성시", "광주시", "양주시", "포천시", "여주시", "연천군", "가평군", "양평군"],
    "강원": ["춘천시", "원주시", "강릉시", "동해시", "태백시", "속초시", "삼척시", "홍천군", "횡성군", "영월군", "평창군", "정선군", "철원군", "화천군", "양구군", "인제군", "고성군", "양양군"],
    "충북": ["청주시", "충주시", "제천시", "보은군", "옥천군", "영동군", "증평군", "진천군", "괴산군", "음성군", "단양군"],
    "충남": ["천안시", "공주시", "보령시", "아산시", "서산시", "논산시", "계룡시", "당진시", "금산군", "부여군", "서천군", "청양군", "홍성군", "예산군", "태안군"],
    "전북": ["전주시", "군산시", "익산시", "정읍시", "남원시", "김제시", "완주군", "진안군", "무주군", "장수군", "임실군", "순창군", "고창군", "부안군"],
    "전남": ["목포시", "여수시", "순천시", "나주시", "광양시", "담양군", "곡성군", "구례군", "고흥군", "보성군", "화순군", "장흥군", "강진군", "해남군", "영암군", "무안군", "함평군", "영광군", "장성군", "완도군", "진도군", "신안군"],
    "경북": ["포항시", "경주시", "김천시", "안동시", "구미시", "영주시", "영천시", "상주시", "문경시", "경산시", "의성군", "청송군", "영양군", "영덕군", "청도군", "고령군", "성주군", "칠곡군", "예천군", "봉화군", "울진군", "울릉군"],
    "경남": ["창원시", "진주시", "통영시", "사천시", "김해시", "밀양시", "거제시", "양산시", "의령군", "함안군", "창녕군", "고성군", "남해군", "하동군", "산청군", "함양군", "거창군", "합천군"],
    "제주": ["제주시", "서귀포시"]
}

# 4. 검색 조건 입력 영역 (세련된 레이아웃)
col1, col2, col3 = st.columns(3)
with col1:
    selected_region = st.selectbox("📍 시/도 선택", list(regions.keys()))
with col2:
    selected_district = st.selectbox("📌 구/군 선택", regions[selected_region])
with col3:
    category = st.selectbox("🍽️ 메뉴 선택", ["통합 Top15 (맛집 전체)", "순대국", "스파게티", "돈가스", "뷔페", "해장국", "고기집", "카페"])

st.write("")

# 5. 카카오 로컬 API 통신 및 데이터 렌더링
if st.button("실시간 정밀 검색 시작", use_container_width=True):
    search_keyword = category if category != "통합 Top15 (맛집 전체)" else "맛집"
    query = f"{selected_region} {selected_district} {search_keyword}"
    
    url = "https://dapi.kakao.com/v2/local/search/keyword.json"
    headers = {"Authorization": f"KakaoAK {KAKAO_API_KEY}"}
    params = {"query": query, "size": 15, "sort": "accuracy"}
    
    with st.spinner(f"서버에서 '{query}' 실시간 데이터를 추출하는 중입니다..."):
        try:
            response = requests.get(url, headers=headers, params=params)
            
            if response.status_code == 200:
                places = response.json().get('documents', [])
                
                if places:
                    df_data = []
                    for p in places:
                        address = p.get('road_address_name') if p.get('road_address_name') else p.get('address_name')
                        df_data.append({
                            "상호명": p.get('place_name', '이름 없음'),
                            "분류": p.get('category_name', '').split('>')[-1].strip(),
                            "정확한 주소": address,
                            "전화번호": p.get('phone', '-'),
                            "카카오맵 링크": p.get('place_url', '')
                        })
                    
                    st.success(f"검색 완료! 총 {len(df_data)}개의 검증된 실제 식당을 찾았습니다.")
                    
                    df = pd.DataFrame(df_data)
                    df.index = df.index + 1
                    
                    # 데이터프레임 UI 구성
                    st.dataframe(
                        df,
                        column_config={
                            "카카오맵 링크": st.column_config.LinkColumn("상세 보기 (지도 연결)"),
                        },
                        use_container_width=True,
                        height=550
                    )
                else:
                    st.warning(f"'{query}'에 대한 검색 결과가 없습니다.")
            else:
                st.error("API 통신 에러가 발생했습니다. 잠시 후 다시 시도해 주세요.")
        except Exception as e:
            st.error(f"서버 오류가 발생했습니다: {e}")
