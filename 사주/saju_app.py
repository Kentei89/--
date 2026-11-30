import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import calendar as _cal_mod
from datetime import datetime, timedelta, timezone
_KST = timezone(timedelta(hours=9))
APP_VERSION = "v2026.12.01.01"
import sys, os, json
from korean_lunar_calendar import KoreanLunarCalendar
import firebase_admin
from firebase_admin import credentials, firestore as _fs

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from saju import (
    get_saju, get_daewoon, get_sewoon, get_wolun, check_sal,
    analyze_saju, analyze_daewoon_narrative, analyze_sewoon_narrative,
    analyze_this_year, analyze_wolun_detail,
    재회운_분석,
    _score_gunghap_typed, _analyze_gunghap_typed,
    analyze_ohaeng, analyze_ohaeng_strength, get_gongmang,
    get_12unsung, get_sipseong,
    CHEONGAN, JIJI, OHAENG_G, OHAENG_J, ANIMALS,
    JIJANGAN, JIJANGAN_IDX, JIJI_EUYANG, OHAENG_IDX, OHAENG_IDX_J,
    _SAL_DESC, _SAL_MODERN, _SEWOON_SS_DESC, _sewoon_ss,
    OHAENG_NAMES,
    get_ilchin, get_yongki, analyze_ilchin_basic, analyze_ilchin_day, explain_yongshin, ilchin_grade, un_grade, sewoon_ss_text, analyze_newyear_summary,
    analyze_romantic_type, judge_strength, get_strength_detail,
    get_gyeokguk, get_yongshin, _year_pillar, get_gyeok_clarity, get_cheongan_hwa, get_sangshin, get_johu_desc, get_job_aptitude, get_jiji_hyeong,
    YUKAHP, CHUNG as JIJI_CHUNG, _CHUNGAN_HAP, SAMHAP, _BANGHAP, HYEONG_3,
    get_palace_analysis, get_mingung, get_deukryeong, get_tonggwan,
    analyze_month_fortune, analyze_sewoon_detail,
)

_JIJI_EMOJI = ['🐀','🐄','🐅','🐇','🐉','🐍','🐎','🐑','🐒','🐓','🐕','🐗']

# 납음오행: 30종 (g//2*6 + j//2) % 30 인덱스
# 튜플: (한글명, 한자명, 오행, 짧은설명, 풀이)
_NAEUM = [
    ('해중금','海中金','금','바다 속에 숨겨진 귀한 금',
     '겉으로는 조용하고 내성적이지만 속에 단단한 의지와 재능을 품고 있어요. 인내심이 강하고 기회가 왔을 때 한 번에 빛을 발하는 스타일이에요. 조급함을 버리고 때를 기다리는 것이 이 기운의 가장 큰 강점이에요.'),
    ('노중화','爐中火','화','화로 속에서 단련되는 불',
     '역경 속에서 더욱 강해지는 기질이에요. 열정적이고 추진력이 강하며 한 번 결심하면 끝까지 밀어붙여요. 충동적인 면도 있지만 그 에너지가 창조의 원동력이 돼요. 감정을 다스리는 연습이 삶을 더 풍요롭게 만들어줘요.'),
    ('대림목','大林木','목','큰 숲을 이루는 웅장한 나무',
     '포용력과 리더십이 강하고 사람들이 자연스럽게 모여드는 매력이 있어요. 계획적이고 체계적이며 장기적 목표를 향해 꾸준히 성장해요. 혼자보다 함께할 때 더 큰 성과를 내는 타입이에요.'),
    ('노방토','路傍土','토','길가에 밟히는 친근한 흙',
     '실용적이고 현실적이며 어떤 환경에도 잘 적응해요. 봉사 정신이 강하고 주변 사람들을 편안하게 만드는 능력이 있어요. 모든 발길을 묵묵히 받아들이는 인내심이 강점이지만, 스스로를 챙기는 것도 잊지 마세요.'),
    ('검봉금','劍鋒金','금','칼날처럼 예리한 금',
     '결단력이 강하고 핵심을 꿰뚫어 보는 직관이 탁월해요. 완벽주의적 성향이 있어 기준이 높지만 그만큼 성취도도 높아요. 날카로움이 대인관계에서 마찰이 되지 않도록 부드러움을 함께 기르는 것이 중요해요.'),
    ('산두화','山頭火','화','산꼭대기를 밝히는 봉화',
     '카리스마가 강하고 존재감이 뚜렷하며 주도적으로 이끄는 능력이 있어요. 어두운 상황에서도 빛을 발하는 타입이에요. 혼자 너무 많은 것을 지려는 경향이 있으니 적절한 위임과 쉬어감이 필요해요.'),
    ('간하수','澗下水','수','계곡을 흐르는 맑은 물',
     '청정하고 지혜로운 기질로 직관력과 통찰력이 뛰어나요. 고요한 가운데 깊이가 있고 말보다 행동으로 신뢰를 쌓아요. 감정이 풍부한 만큼 스트레스 관리와 감정 표현의 균형이 중요해요.'),
    ('성두토','城頭土','토','성벽을 이루는 견고한 흙',
     '책임감이 강하고 신뢰할 수 있으며 가족과 주변을 지키는 데서 보람을 느껴요. 변화보다 안정을 선호하지만 그 기반 위에서 꾸준히 성장해요. 지나친 고집은 유연성을 잃게 할 수 있으니 주의하세요.'),
    ('백랍금','白蠟金','금','흰 납처럼 부드러운 금',
     '세련된 감각과 유연한 사고로 다양한 환경에서 빛을 발해요. 예술적 감각이 풍부하고 사교적이에요. 어떤 모양으로도 변할 수 있는 적응력이 강점이지만, 자신만의 중심을 단단히 잡는 것이 중요해요.'),
    ('양류목','楊柳木','목','버들처럼 유연한 나무',
     '강하게 밀어붙이기보다 부드러운 방식으로 상황을 이끌어가는 스타일이에요. 바람에 흔들려도 뿌리를 잃지 않는 내면의 단단함이 있어요. 적응력과 포용력이 뛰어나고, 흔들리는 것처럼 보여도 속은 단단한 사람이에요.'),
    ('천중수','泉中水','수','깊은 샘에서 솟는 물',
     '내면에서 아이디어와 에너지가 끊임없이 솟아나는 창의적 기질이에요. 고요한 곳에서 가장 빛을 발하고, 겉으로는 조용해도 내면에서는 끊임없이 성장해요. 지속력과 깊이가 이 기운의 핵심 강점이에요.'),
    ('옥상토','屋上土','토','지붕 위의 흙',
     '이상이 높고 명예를 중시하며 사회적 위치에 신경을 써요. 높은 곳에 있지만 흔들리기 쉬운 불안정함도 함께 있어요. 현실적 토대를 단단히 하는 것과 실패를 받아들이는 유연함이 이 사람의 핵심 과제예요.'),
    ('벽력화','霹靂火','화','천둥번개처럼 강렬한 불',
     '순간적이고 강렬한 에너지로 임팩트 있는 결과를 만들어내요. 직관이 뛰어나고 결정이 빠르며 혁신적인 아이디어가 강점이에요. 충동성을 다스리면 가장 강한 무기가 되는 기운이에요.'),
    ('송백목','松柏木','목','소나무처럼 강인한 나무',
     '원칙을 지키고 의리가 있으며 어려운 환경에서도 흔들리지 않아요. 외유내강형으로 겉은 부드럽지만 속은 단단해요. 고집스러울 때도 있지만 그 신념이 주변의 신뢰를 만들어줘요.'),
    ('장류수','長流水','수','멀리 흐르는 긴 강물',
     '긴 호흡으로 목표를 향해 나아가는 기질이에요. 방향이 정해지면 멈추지 않는 인내심이 강점이에요. 여러 분야를 넘나들며 경험을 쌓고, 성급함보다 꾸준함이 이 사람의 최고 무기예요.'),
    ('사중금','沙中金','금','모래 속에 묻힌 금',
     '노력과 시간이 쌓이면 진가가 드러나는 기질이에요. 겉으로는 평범해 보여도 내면에 뚜렷한 가치와 재능을 품고 있어요. 한 번 인정받으면 확고해지지만, 조급함을 내려놓는 것이 가장 중요해요.'),
    ('산하화','山下火','화','산 아래 꺼져가는 불',
     '드러내지 않고 조용히 주변을 돌보는 헌신적인 성향이에요. 잔잔하지만 온기로 주변을 따뜻하게 하는 기질이에요. 감정을 표현하는 데 서툴지만 진심이 깊어요. 자신의 온기가 소진되지 않도록 스스로를 챙기세요.'),
    ('평지목','平地木','목','평지에서 자라는 나무',
     '안정적 환경에서 꾸준히 성장하는 실용적이고 현실적인 기질이에요. 화려하지 않지만 믿음직스러운 사람으로 인정받아요. 때로는 도전과 변화를 의식적으로 만들어야 성장이 더 빨라져요.'),
    ('벽상토','壁上土','토','벽 위의 불안정한 흙',
     '민감하고 감수성이 풍부하며 예술적 감각이 뛰어나요. 변화와 적응이 많은 삶을 살지만 그 불안정함이 창의성의 원천이 되기도 해요. 심리적 안정망을 만드는 것이 이 기운의 평생 과제예요.'),
    ('금박금','金箔金','금','얇은 금박처럼 화려한 금',
     '미적 감각이 뛰어나고 사람들에게 첫인상이 강하게 남아요. 화려하고 세련된 기질이지만 내면의 깊이도 단단히 채워야 오래 빛날 수 있어요. 자신의 가치를 포장보다 실력으로 증명하는 연습이 필요해요.'),
    ('복등화','覆燈火','화','엎어진 등불, 꺼지기 직전',
     '역경 속에서 더 강해지고 끝날 것 같은 상황에서도 반전을 만들어내는 저력이 있어요. 드라마틱한 삶의 굴곡이 많지만 그 과정에서 내면이 깊어져요. 감정 소진에 주의하고 꺼지지 않도록 충전의 시간을 챙기세요.'),
    ('천하수','天河水','수','하늘의 은하수',
     '틀에 얽매이지 않고 자신만의 세계를 구축하는 독창성이 강해요. 이상이 높고 꿈이 크지만 현실과의 접지점을 찾는 것이 과제예요. 광활한 상상력이 가장 큰 자산이에요.'),
    ('대역토','大驛土','토','큰 역참의 활동적인 흙',
     '사교성이 뛰어나고 네트워크를 만드는 능력이 강해요. 사람과 정보가 모여드는 활동적인 기질이에요. 바쁘게 움직이는 것이 체질에 맞지만, 중심을 잃지 않고 진짜 깊은 관계를 선별하는 지혜도 필요해요.'),
    ('차천금','釵釧金','금','비녀·팔찌처럼 세련된 금',
     '미적 감각과 우아함이 뛰어나고 사람들에게 매력적으로 보여요. 실용성과 아름다움을 동시에 추구하는 성향으로 예술·패션·디자인 분야에서 빛을 발해요. 겉모습만큼 내실을 쌓는 것이 중요해요.'),
    ('상자목','桑柘木','목','뽕나무처럼 실용적인 나무',
     '현실적이고 손재주가 있으며 주변에 도움이 되는 기질이에요. 화려하지 않지만 없어서는 안 될 사람이에요. 누군가에게 필요한 존재가 되는 것에서 보람을 찾지만, 스스로의 가치를 더 당당하게 표현하는 연습도 필요해요.'),
    ('대계수','大溪水','수','큰 계곡의 풍부한 물',
     '에너지가 넘치고 다양한 경험을 두려워하지 않아요. 감수성이 풍부하고 변화 속에서 성장하는 역동적인 기질이에요. 에너지를 한 방향으로 모아 집중하는 것이 성과를 높이는 핵심이에요.'),
    ('사중토','沙中土','토','모래 속의 유연한 흙',
     '어느 환경에서나 자기 자리를 찾는 적응력이 뛰어나요. 겉으로는 흩어진 것 같아도 내면에는 단단한 중심이 있어요. 경계를 명확히 하는 것이 스스로를 지키고 성장하는 방법이에요.'),
    ('천상화','天上火','화','태양처럼 강렬한 하늘의 불',
     '카리스마가 넘치고 어디서나 존재감이 빛나요. 열정과 에너지가 강해 주변을 환하게 밝히지만 그만큼 소진되기 쉬워요. 자신의 빛을 나눠주면서도 꺼지지 않도록 충전의 시간을 반드시 챙기세요.'),
    ('석류목','石榴木','목','석류나무처럼 단단한 나무',
     '겉은 강하고 신중하지만 내면에는 풍부한 감정과 재능을 품고 있어요. 천천히 신뢰를 쌓고 한 번 믿으면 끝까지 가는 의리가 있어요. 마음을 여는 데 시간이 걸리지만 그만큼 깊고 진한 관계를 만들어요.'),
    ('대해수','大海水','수','드넓은 대해의 물',
     '모든 것을 받아들이는 너그러움과 광대한 시각이 강점이에요. 큰 그림을 보는 능력이 뛰어나지만 작은 일에 소홀해지기 쉬워요. 세부 사항을 챙기는 습관이 이 기운의 잠재력을 더 완성시켜줘요.'),
]
_NAEUM_CLR = {'목':'#15803d','화':'#dc2626','토':'#b45309','금':'#4b5563','수':'#1d4ed8'}

def _get_naeum(g, j):
    idx = (j + 12 * (((g - j) // 2) % 5)) // 2 % 30
    return _NAEUM[idx]  # (한글명, 한자명, 오행, 설명)

def _get_pillar_relations(pillars, no_time=False):
    order = [2, 1, 0] if no_time else [3, 2, 1, 0]
    hdrs  = ['일', '월', '년'] if no_time else ['시', '일', '월', '년']
    chips = []
    for i in range(len(order) - 1):
        pi, pj = order[i], order[i+1]
        g1, j1 = pillars[pi]
        g2, j2 = pillars[pj]
        pair = hdrs[i] + hdrs[i+1]
        fs_g = frozenset({g1, g2})
        if fs_g in _CHUNGAN_HAP:
            chips.append(('천간합', f'{pair}주 {_CHUNGAN_HAP[fs_g]}', '#065f46', '#d1fae5', '#34d399'))
        fs_j = frozenset({j1, j2})
        for cs in JIJI_CHUNG:
            if fs_j == cs:
                chips.append(('지지충', f'{pair}주 {JIJI[j1]}{JIJI[j2]}충', '#991b1b', '#fee2e2', '#fca5a5'))
                break
        if fs_j in YUKAHP:
            chips.append(('육합', f'{pair}주 {YUKAHP[fs_j]}', '#1e40af', '#dbeafe', '#93c5fd'))
    all_j = {pillars[i][1] for i in order}
    for fs, nm in SAMHAP:
        if fs.issubset(all_j):
            chips.append(('삼합', nm, '#6d28d9', '#ede9fe', '#c4b5fd'))
    for fs, nm in _BANGHAP:
        if fs.issubset(all_j):
            chips.append(('방합', nm, '#0369a1', '#e0f2fe', '#7dd3fc'))
    for fs, nm in HYEONG_3:
        if len(fs & all_j) >= 2:
            chips.append(('형', nm, '#9d174d', '#fce7f3', '#f9a8d4'))
    return chips


_TERM_TIPS = {
    # 십성
    '일간': '사주에서 나 자신을 나타내는 핵심 천간',
    '비견': '같은 오행·음양 → 자립심, 자존감, 경쟁',
    '겁재': '같은 오행·반대 음양 → 강한 의욕, 충동, 경쟁심',
    '식신': '일간이 생하는 같은 음양 → 창의력, 표현, 복록',
    '상관': '일간이 생하는 반대 음양 → 표현 욕구, 변화, 관성 극',
    '편재': '일간이 극하는 같은 음양 → 재물, 아버지, 여명의 남편',
    '정재': '일간이 극하는 반대 음양 → 정직한 수입, 절약, 내조',
    '편관': '일간을 극하는 같은 음양 → 권력, 도전, 칠살(七殺)',
    '정관': '일간을 극하는 반대 음양 → 명예, 법, 직장, 여명의 남편',
    '편인': '일간을 생하는 같은 음양 → 학문, 종교, 편협, 도식(倒食)',
    '정인': '일간을 생하는 반대 음양 → 어머니, 학업, 자격증',
    # 십이운성
    '장생': '장생(長生) — 새로운 시작, 성장의 에너지',
    '목욕': '목욕(沐浴) — 감성과 욕망이 강한 매력적 에너지',
    '관대': '관대(冠帶) — 자립을 시작하는 성인식 에너지',
    '건록': '건록(建祿) — 자립·직업·자수성가의 에너지',
    '제왕': '제왕(帝旺) — 가장 강한 전성기의 에너지',
    '쇠':   '쇠(衰) — 한 고비 넘긴 성숙한 에너지',
    '병':   '병(病) — 힘이 빠지며 쉬는 에너지',
    '사':   '사(死) — 오행이 소멸하는 에너지',
    '묘':   '묘(墓) — 창고처럼 보존되는 에너지',
    '절':   '절(絶) — 완전히 소멸, 새 시작 전 에너지',
    '태':   '태(胎) — 잉태처럼 가능성만 있는 에너지',
    '양':   '양(養) — 성장 준비 중인 에너지',
    # 오행
    '목': '목(木) — 봄, 성장, 인(仁), 간·담',
    '화': '화(火) — 여름, 열정, 예(禮), 심장',
    '토': '토(土) — 환절기, 중재, 신(信), 비위',
    '금': '금(金) — 가을, 결단, 의(義), 폐·대장',
    '수': '수(水) — 겨울, 지혜, 지(智), 신장·방광',
    # 합충파해형
    '합':   '합(合) — 두 기운이 결합해 새 오행이 됨. 협력·조화',
    '충':   '충(沖) — 정반대 기운이 충돌. 변화·이동·갈등',
    '파':   '파(破) — 기운이 깨짐. 어긋남·틀어짐',
    '해':   '해(害) — 기운이 서로 해침. 방해·손상',
    '형':   '형(刑) — 기운이 불화. 법적 갈등, 반면 강인함도 키움',
    '공망': '공망(空亡) — 기운이 공백인 상태. 실속 없거나 허무함',
    # 기타
    '신강': '신강(身强) — 일간 세력이 강한 사주. 용신은 극설(克洩)하는 오행',
    '신약': '신약(身弱) — 일간 세력이 약한 사주. 용신은 생부(生扶)하는 오행',
    '중화': '중화(中和) — 일간 세력이 균형을 이룬 사주',
    '용신': '용신(用神) — 사주를 균형 잡아주는 핵심 오행. 이 오행이 강한 시기가 길운',
    '기신': '기신(忌神) — 사주를 해치는 오행. 이 오행이 강한 시기에 주의 필요',
    '대운': '대운(大運) — 10년 단위의 큰 흐름',
    '세운': '세운(歲運) — 1년 단위의 흐름, 그 해의 기운',
    '월운': '월운(月運) — 1달 단위의 흐름',
}

# 천간극(天干剋) — 합·충이 아닌 순수 상극 관계만 포함
# key: frozenset([천간인덱스A, 천간인덱스B])  value: (이름, 오행관계, 설명)
_CHUNGAN_KEUK = {
    frozenset([0, 4]): ('갑무극(甲戊剋)', '목극토', '강한 추진력이 안정과 기반을 흔드는 구조. 실행 과정에서 현실 장벽과 마찰이 생기기 쉬워요.'),
    frozenset([1, 4]): ('을무극(乙戊剋)', '목극토', '부드러운 노력이 현실 장벽에 반복적으로 부딪히는 구조예요.'),
    frozenset([1, 5]): ('을기극(乙己剋)', '목극토', '섬세한 감각이 규범·현실과 충돌해 정신적 갈등이 쌓이기 쉬운 구조예요.'),
    frozenset([2, 6]): ('병경극(丙庚剋)', '화극금', '열정과 감성이 결단력·원칙과 부딪히는 구조. 강한 두 에너지가 충돌해요.'),
    frozenset([3, 6]): ('정경극(丁庚剋)', '화극금', '따뜻한 감수성이 냉철한 원칙에 억눌리기 쉬운 구조예요.'),
    frozenset([3, 7]): ('정신극(丁辛剋)', '화극금', '감성과 예민함이 서로 자극하며 정서적 긴장이 만들어지는 구조예요.'),
    frozenset([4, 8]): ('무임극(戊壬剋)', '토극수', '현실·규범이 직관과 이상을 가로막는 구조. 답답함이 쌓이기 쉬워요.'),
    frozenset([5, 8]): ('기임극(己壬剋)', '토극수', '현실 감각이 이상과 충돌해 실현이 어렵게 느껴지는 구조예요.'),
    frozenset([5, 9]): ('기계극(己癸剋)', '토극수', '규범·현실이 직관과 감수성을 억압하는 구조. 정신적 중압감과 스트레스가 쌓이기 쉬워요.'),
    frozenset([6, 1]): ('경을극(庚乙剋)', '금극목', '단호한 압박이 부드러운 성장을 위축시키는 구조예요.'),
    frozenset([0, 7]): ('신갑극(辛甲剋)', '금극목', '날카로운 판단이 추진력을 억누르는 구조. 실행에 제약이 반복되기 쉬워요.'),
    frozenset([2, 9]): ('계병극(癸丙剋)', '수극화', '냉철한 현실 감각이 열정과 표현력을 식히는 구조예요.'),
}

def _find_cheongan_keuk(pillars):
    gans = [pillars[i][0] for i in range(len(pillars))]
    found = []
    for ii in range(len(gans)):
        for jj in range(ii + 1, len(gans)):
            fs = frozenset([gans[ii], gans[jj]])
            if fs in _CHUNGAN_KEUK:
                found.append(_CHUNGAN_KEUK[fs])
    return found

def _tip(term: str) -> str:
    if term in _TERM_TIPS:
        return (
            f'<abbr title="{_TERM_TIPS[term]}" '
            f'style="text-decoration:underline dotted #9c7dda88; cursor:help; font-style:normal;">'
            f'{term}</abbr>'
        )
    return term

REL_OPTIONS = {
    '연인':         '인연',
    '썸':           '썸',
    '전 연인':      '전연인',
    '친구':         '친구',
    '형제·자매':    '형제자매',
    '직장 동료':    '직장_동료',
    '직장 동업자':  '직장_동업',
    '직장 상사':    '직장_상사',
    '직장 부하':    '직장_부하',
    '부모':         '부모',
    '자식':         '자식',
}
GRADE_LABELS = {
    '인연':      ['▽ 어려움','△ 주의','○ 보통','◎ 좋음','★ 매우 좋음'],
    '썸':        ['▽ 끌림약함','△ 설렘부족','○ 호감','◎ 강한 끌림','★ 운명적 설렘'],
    '전연인':    ['▽ 재회비권장','△ 신중','○ 조건부','◎ 권장','★ 강력권장'],
    '친구':      ['▽ 안맞음','△ 주의','○ 보통','◎ 좋음','★ 베프'],
    '형제자매':  ['▽ 에너지충돌','△ 주의','○ 보통','◎ 좋음','★ 최상'],
    '직장_동료': ['▽ 불화','△ 주의','○ 보통','◎ 좋음','★ 최고동료'],
    '직장_동업': ['▽ 동업위험','△ 주의','○ 보통','◎ 좋음','★ 최고파트너'],
    '직장_상사': ['▽ 갈등','△ 주의','○ 보통','◎ 좋음','★ 최상의상사'],
    '직장_부하': ['▽ 어려운부하','△ 주의','○ 보통','◎ 좋음','★ 최상의부하'],
    '부모':      ['▽ 에너지충돌','△ 주의','○ 보통','◎ 좋음','★ 최상'],
    '자식':      ['▽ 에너지충돌','△ 주의','○ 보통','◎ 좋음','★ 최상'],
}

st.set_page_config(
    page_title="사주 분석",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;600;700&display=swap');

    /* 색 규칙: 보라(기본) + 초록(길·용신) + 빨강(흉·기신). 오행색은 명식표·오행차트·달력에서만. */

    /* ── 폰트 & 배경 ────────────────────────────────────────── */
    html, body, [class*="css"] {
        font-family: 'Noto Sans KR', 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif;
    }
    .stApp { background: #faf8ff; min-height: 100vh; }
    [data-testid="stMainBlockContainer"] {
        max-width: 880px !important;
        padding: 4rem 1.5rem 4rem !important;
    }
    .grp-header {
        font-size: 1.02rem; font-weight: 800; color: #4c1d95;
        margin: 22px 0 6px; padding: 8px 2px 6px;
        border-bottom: 1px solid #e3dcf5;
    }

    /* ── 텍스트 ─────────────────────────────────────────────── */
    p, li, .stMarkdown { color: #2d2250; line-height: 1.8; }
    h2, h3, h4, h5, h6 { color: #4c1d95 !important; }
    strong { color: #2d1f60; }

    /* ── 제목 ───────────────────────────────────────────────── */
    h1 {
        text-align: center;
        font-size: 1.7rem !important;
        color: #4c1d95 !important;
        padding-bottom: 0.1rem;
        letter-spacing: -0.5px;
    }
    /* 해설 본문 안의 제목은 작게 */
    .stTabs h1, .stTabs h2 {
        font-size: 1.15rem !important; text-align: left;
        margin: 4px 0 8px !important; padding: 0.4rem 0 0.2rem !important;
    }
    .stTabs h3 { font-size: 1.05rem !important; padding: 0.4rem 0 0.2rem !important; }
    .stTabs h4, .stTabs h5 { font-size: 0.98rem !important; padding: 0.4rem 0 0.2rem !important; }

    /* ── 탭 1단: 페이지 (채운 보라) ─────────────────────────── */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px; justify-content: safe center;
        background: transparent; padding-bottom: 0;
    }
    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [data-baseweb="tab-border"] { display: none !important; }
    .stTabs [data-baseweb="tab"] {
        font-size: 0.95rem; font-weight: 600;
        padding: 8px 22px; height: auto;
        border-radius: 999px;
        background: #f1ebff; border: 1px solid #e3dcf5;
        color: #5b21b6;
    }
    .stTabs [data-baseweb="tab"] p { color: inherit !important; font-weight: inherit; font-size: inherit; }
    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        background: #6d28d9; border-color: #6d28d9; color: #fff;
    }
    .stTabs [data-baseweb="tab-panel"] { background: transparent; padding-top: 1.1rem; }

    /* ── 탭 2단: 결과 구역 (밑줄) ───────────────────────────── */
    .stTabs .stTabs [data-baseweb="tab-list"] {
        gap: 2px; justify-content: flex-start;
        border-bottom: 1px solid #e3dcf5;
    }
    .stTabs .stTabs [data-baseweb="tab"] {
        background: transparent; border: none;
        border-bottom: 3px solid transparent; border-radius: 0;
        padding: 8px 16px; font-size: 0.95rem; color: #7c6aa8;
    }
    .stTabs .stTabs [data-baseweb="tab"][aria-selected="true"] {
        background: transparent; border-bottom-color: #6d28d9; color: #4c1d95;
    }
    .stTabs .stTabs [data-baseweb="tab-panel"] { padding-top: 0.9rem; }

    /* ── 탭 3단: 세부 항목 (작은 알약) ──────────────────────── */
    .stTabs .stTabs .stTabs [data-baseweb="tab-list"] {
        gap: 6px; border-bottom: none; flex-wrap: wrap;
    }
    .stTabs .stTabs .stTabs [data-baseweb="tab"] {
        background: #fff; border: 1px solid #ddd4f8; border-radius: 999px;
        padding: 4px 13px; font-size: 0.85rem; font-weight: 600; color: #6b5a99;
    }
    .stTabs .stTabs .stTabs [data-baseweb="tab"][aria-selected="true"] {
        background: #ede9fe; border: 1px solid #a78bfa; color: #4c1d95;
    }
    .stTabs .stTabs .stTabs [data-baseweb="tab-panel"] { padding-top: 0.7rem; }

    /* ── 버튼 ───────────────────────────────────────────────── */
    .stButton > button[kind="primary"],
    .stFormSubmitButton > button,
    .stFormSubmitButton > button:focus,
    .stFormSubmitButton > button:active {
        background: #6d28d9 !important;
        color: #fff !important; border: none !important;
        border-radius: 10px; font-size: 1rem;
        font-weight: 700; padding: 11px 0;
    }
    .stButton > button[kind="primary"] p,
    .stFormSubmitButton > button p { color: #fff !important; font-weight: 700; }
    .stButton > button[kind="primary"]:hover,
    .stFormSubmitButton > button:hover { background: #5b21b6 !important; }
    .stButton > button:not([kind="primary"]),
    .stDownloadButton > button {
        background: #fff !important;
        border: 1px solid #ddd4f8 !important;
        color: #5b21b6 !important;
        border-radius: 8px !important;
    }
    .stButton > button:not([kind="primary"]) p,
    .stDownloadButton > button p { color: #5b21b6 !important; }

    /* ── 입력 폼 · 익스팬더 ─────────────────────────────────── */
    [data-testid="stForm"] {
        border: 1px solid #e3dcf5 !important; border-radius: 12px !important; background: #fff;
    }
    [data-testid="stExpander"] [data-testid="stForm"] { border: none !important; padding: 0 !important; }
    [data-testid="stExpander"] details {
        border: 1px solid #e3dcf5 !important; border-radius: 10px !important;
        background: #fff;
    }
    [data-testid="stExpander"] summary { color: #4c1d95; }
    [data-testid="stExpander"] summary p { font-weight: 600; color: #4c1d95; }

    /* ── 카드 · 칩 ──────────────────────────────────────────── */
    .card {
        background: #fff; border: 1px solid #e3dcf5; border-radius: 12px;
        padding: 12px 16px; margin: 8px 0;
    }
    .card-lbl { font-size: 0.75rem; font-weight: 700; color: #8b77b8; margin-bottom: 3px; }
    .chips { display: flex; flex-wrap: wrap; gap: 6px; margin: 10px 0 4px; }
    .chip {
        background: #f5f0ff; border: 1px solid #ddd4f8; color: #5b21b6;
        padding: 3px 11px; border-radius: 999px; font-size: 0.8rem; font-weight: 600;
    }
    .chip.good { background: #f0fdf4; border-color: #bbf7d0; color: #166534; }
    .chip.warn { background: #fef2f2; border-color: #fecaca; color: #b91c1c; }
    .chip[title] { cursor: help; }
    .chip-line { font-size: 0.8rem; color: #4b4468; line-height: 1.7; margin: 2px 0; }
    .chip-line b { font-weight: 700; }

    /* 궁합·재회 핵심 요약 */
    .kp { display: flex; gap: 10px; align-items: baseline; padding: 4px 0; font-size: 0.9rem; color: #2d2250; line-height: 1.6; }
    .kp-tag {
        flex: 0 0 auto; font-size: 0.75rem; font-weight: 700; border-radius: 6px;
        padding: 1px 8px; background: #f5f0ff; color: #5b21b6; border: 1px solid #ddd4f8;
    }
    .kp-tag.good { background: #f0fdf4; color: #166534; border-color: #bbf7d0; }
    .kp-tag.warn { background: #fef2f2; color: #b91c1c; border-color: #fecaca; }

    /* 달력 범례 */
    .cal-legend { font-size: 0.78rem; color: #6b5a99; line-height: 2; margin: 6px 0 2px; }
    .cal-legend span { display: inline-block; margin-right: 12px; white-space: nowrap; }
    .cal-legend i {
        display: inline-block; width: 13px; height: 13px; border-radius: 3px;
        vertical-align: -2px; margin-right: 4px; border: 1px solid rgba(0,0,0,0.08);
    }
    .cal-legend b { color: #fff; font-weight: 700; font-size: 0.72rem; border-radius: 4px; padding: 1px 6px; }

    /* ── 점수 카드 ──────────────────────────────────────────── */
    .score-card {
        background: #6d28d9;
        color: white; border-radius: 14px;
        padding: 18px 24px; text-align: center;
        margin-bottom: 12px;
    }
    .score-card .score-num { font-size: 2.6rem; font-weight: 800; line-height: 1; color: #fff; }
    .score-card .score-label { font-size: 0.95rem; opacity: 0.95; margin-top: 6px; color: #ede9fe; }

    /* ── 섹션 헤더 ──────────────────────────────────────────── */
    .sec-header {
        font-size: 1.02rem; font-weight: 700;
        color: #4c1d95; padding: 7px 0 5px 0;
        border-bottom: 1px solid #e3dcf5; margin: 14px 0 10px;
        letter-spacing: -0.3px;
    }

    hr { border: none; border-top: 1px solid #e3dcf5; margin: 20px 0; }
    .stCaption, .stCaption p, [data-testid="stCaptionContainer"] p { color: #8b77b8 !important; font-size: 0.82rem !important; }
    [data-testid="stDataFrame"] { border-radius: 8px; overflow: hidden; }
    [data-testid="stDataFrame"] th { background: #ede9fe !important; color: #4c1d95 !important; }
    [data-testid="stSidebar"] { background: #f3efff !important; border-right: 1px solid #e3dcf5; }
    .stAlert { border-radius: 8px !important; }
    .app-foot { text-align: center; color: #b3a6d4; font-size: 0.75rem; margin-top: 36px; }

    /* ── 모바일 ─────────────────────────────────────────────── */
    @media (max-width: 640px) {
        [data-testid="stMainBlockContainer"] {
            padding-left: 0.8rem !important; padding-right: 0.8rem !important; max-width: 100% !important;
        }
        h1 { font-size: 1.35rem !important; }
        .stTabs [data-baseweb="tab-list"] { gap: 4px !important; justify-content: flex-start !important; }
        .stTabs [data-baseweb="tab"] { font-size: 0.85rem !important; padding: 6px 13px !important; }
        .stTabs .stTabs [data-baseweb="tab"] { font-size: 0.88rem !important; padding: 7px 11px !important; }
        .stTabs .stTabs .stTabs [data-baseweb="tab"] { font-size: 0.8rem !important; padding: 3px 10px !important; }
        [data-testid="stExpander"] summary p { font-size: 0.93rem !important; }
        .score-card { padding: 12px 14px !important; }
        .score-card .score-num { font-size: 2rem !important; }
        .sec-header { font-size: 0.95rem !important; }
        .stButton > button[kind="primary"], .stFormSubmitButton > button { font-size: 0.9rem !important; padding: 10px 0 !important; }
        p, li, .stMarkdown { line-height: 1.7 !important; font-size: 0.93rem !important; }
    }
</style>
""", unsafe_allow_html=True)


# analyze_saju() 결과를 주제별로 쪼개는 기준 (각 구획의 첫 줄 접두어)
_SAJU_SEC_MARKS = [
    ('궁성', '**🏛 궁성'), ('명궁', '**🏯 명궁'), ('용신', '**🔮 격국'),
    ('개운', '**✨ 맞춤 개운법'), ('재물', '**💰 재물운'), ('연애', '**❤️ 연애'),
    ('직업', '**💼 직업'), ('건강', '**🌿 건강'), ('관계', '**🔗 '),
    ('신살', '**🌟 주요 신살'), ('운성', '**⭐ 일주 12운성'), ('일주론', '**📖 일주론'),
]


def _split_saju_text(text):
    """사주 해설 전문을 {주제: 본문} 으로 나눈다. 각 기준은 처음 한 번만 적용."""
    secs, cur, seen = {'성격': []}, '성격', set()
    for ln in text.split('\n'):
        s = ln.strip()
        if cur == '성격' and not secs['성격'] and s.startswith('## '):
            continue  # 맨 위 제목 줄은 화면 제목과 겹쳐서 뺌
        for key, mark in _SAJU_SEC_MARKS:
            if key not in seen and s.startswith(mark):
                seen.add(key)
                cur = key
                secs[cur] = []
                break
        secs[cur].append(ln)
    out = {}
    for key, lines in secs.items():
        while lines and lines[0].strip() in ('', '---'):
            lines.pop(0)
        while lines and lines[-1].strip() in ('', '---'):
            lines.pop()
        if lines:
            out[key] = '\n'.join(lines)
    return out


def _narr_sec(secs, *keys):
    """나눈 해설 중 원하는 주제만 차례로 출력."""
    shown = False
    for k in keys:
        if secs.get(k):
            _narr(secs[k])
            shown = True
    if not shown:
        st.caption("해당 내용이 없어요.")


def _md(text: str) -> str:
    """엔진 해설을 st.markdown에 넣기 전 처리 — '~'가 한 줄에 두 번 나오면 취소선으로 그려지므로 이스케이프한다."""
    return (text or '').replace('~', '\\~')


def _narr(text: str):
    import re
    lines = [l.strip() for l in _md(text).split('\n')]
    chunks: list[str] = []
    body_buf: list[str] = []

    def flush():
        if body_buf:
            chunks.append('  \n'.join(body_buf))
            body_buf.clear()

    for line in lines:
        if not line:
            flush(); continue
        # 터미널 구분선 (─ ━ = 등 5자 이상) → 건너뜀
        if re.match(r'^[─━═─]{5,}$', line):
            flush(); continue
        # 마크다운 수평선 --- → 그대로
        if line == '---':
            flush(); chunks.append('---'); continue
        # 마크다운 헤딩 ## ### ... → 그대로
        if re.match(r'^#{1,6} ', line):
            flush(); chunks.append(line); continue
        # 마크다운 인용구 > → 그대로
        if line.startswith('> '):
            flush(); chunks.append(line); continue
        # ◈ 메인 제목
        if line.startswith('◈ '):
            flush(); chunks.append(f'### {line[2:]}'); continue
        # ◆ 섹션
        if line.startswith('◆ '):
            flush(); chunks.append(f'---\n#### {line[2:]}'); continue
        # ▶ 서브섹션
        if line.startswith('▶ '):
            flush(); chunks.append(f'**▶ {line[2:]}**'); continue
        # ★ 강조
        if line.startswith('★ '):
            flush(); chunks.append(f'**★ {line[2:]}**'); continue
        # ⚠ ❌ ✅ 판정
        if line[:1] in ('⚠', '❌', '✅'):
            flush(); chunks.append(f'> {line}'); continue
        # → ※ 메모
        if line.startswith('→ ') or line.startswith('※ '):
            flush(); chunks.append(f'> {line}'); continue
        # • 불릿
        if line.startswith('• '):
            body_buf.append(f'- {line[2:]}'); continue
        # [이름] 레이블
        if re.match(r'^\[.+?\]$', line):
            flush(); chunks.append(f'**{line}**'); continue
        body_buf.append(line)

    flush()
    st.markdown('\n\n'.join(chunks))


def _parse_time(raw: str):
    """'1745', '17:45', '17 45' 등을 (hour, minute)으로 파싱. 실패 시 None."""
    s = raw.strip().replace(":", "").replace(" ", "")
    if not s.isdigit():
        return None
    if len(s) <= 2:
        h, m = int(s), 0
    elif len(s) == 3:
        h, m = int(s[0]), int(s[1:])
    else:
        h, m = int(s[:-2]), int(s[-2:])
    if 0 <= h <= 23 and 0 <= m <= 59:
        return h, m
    return None


# ── Firebase 초기화 ──────────────────────────────────────────
_PROFILES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "profiles.json")
_FB_KEY_FILE   = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "saju-9300e-firebase-adminsdk-fbsvc-8d97bee29f.json")

@st.cache_resource
def _get_db():
    if not firebase_admin._apps:
        try:
            s = st.secrets["firebase"]
            info = {
                "type":             s["type"],
                "project_id":       s["project_id"],
                "private_key_id":   s["private_key_id"],
                "private_key":      s["private_key"].replace("\\n", "\n"),
                "client_email":     s["client_email"],
                "client_id":        s["client_id"],
                "auth_uri":         "https://accounts.google.com/o/oauth2/auth",
                "token_uri":        "https://oauth2.googleapis.com/token",
            }
            cred = credentials.Certificate(info)
        except Exception:
            cred = credentials.Certificate(_FB_KEY_FILE)
        firebase_admin.initialize_app(cred)
    return _fs.client()

def _load_profiles() -> dict:
    try:
        doc = _get_db().collection("saju").document("profiles").get()
        if doc.exists:
            return doc.to_dict().get("data", {})
    except Exception:
        pass
    if os.path.exists(_PROFILES_FILE):
        try:
            with open(_PROFILES_FILE, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def _save_profiles(profiles: dict):
    try:
        _get_db().collection("saju").document("profiles").set({"data": profiles})
    except Exception:
        pass
    try:
        with open(_PROFILES_FILE, "w", encoding="utf-8") as f:
            json.dump(profiles, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

def _profile_bar(key: str):
    """프로필 바 — 이름 칩 원클릭 로드"""
    if '_profiles_cache' not in st.session_state:
        st.session_state['_profiles_cache'] = _load_profiles()
    profiles = st.session_state['_profiles_cache']
    names = list(profiles.keys())

    def _load_profile(pname):
        p = profiles.get(pname)
        if not p:
            return
        st.session_state[f"{key}_name"]     = p.get("name", "")
        st.session_state[f"{key}_gender"]   = p.get("gender", "남")
        st.session_state[f"{key}_caltype"]  = p.get("caltype", "양력")
        st.session_state[f"{key}_year"]     = p.get("year", 1990)
        st.session_state[f"{key}_month"]    = p.get("month", 1)
        st.session_state[f"{key}_day"]      = p.get("day", 1)
        st.session_state[f"{key}_notime"]   = p.get("no_time", False)
        st.session_state[f"{key}_time_raw"] = p.get("time_raw", "")
        st.session_state[f"{key}_city"]      = p.get("city", "서울특별시")
        st.session_state[f"{key}_isleap"]   = p.get("is_leap", False)
        st.session_state[f"{key}_relstatus"]= p.get("rel_status", "솔로")

    def _save():
        pname = str(st.session_state.get(f"{key}_name", "")).strip()
        if not pname:
            return
        profiles[pname] = {
            "name":     pname,
            "gender":   st.session_state.get(f"{key}_gender", "남"),
            "caltype":  st.session_state.get(f"{key}_caltype", "양력"),
            "year":     int(st.session_state.get(f"{key}_year", 1990)),
            "month":    int(st.session_state.get(f"{key}_month", 1)),
            "day":      int(st.session_state.get(f"{key}_day", 1)),
            "no_time":  st.session_state.get(f"{key}_notime", False),
            "time_raw": st.session_state.get(f"{key}_time_raw", ""),
            "city":       st.session_state.get(f"{key}_city", "서울특별시"),
            "is_leap":    st.session_state.get(f"{key}_isleap", False),
            "rel_status": st.session_state.get(f"{key}_relstatus", "솔로"),
        }
        _save_profiles(profiles)

    def _delete():
        sel = st.session_state.get(f"{key}_active_profile", "")
        if sel and sel in profiles:
            del profiles[sel]
            _save_profiles(profiles)
            st.session_state.pop(f"{key}_active_profile", None)

    if names:
        st.markdown(
            '<div style="font-size:0.78rem;color:#7c5cb8;margin-bottom:4px;font-weight:600;">저장된 프로필</div>',
            unsafe_allow_html=True,
        )
        chip_cols = st.columns(min(len(names), 4) + 1)
        for idx, pname in enumerate(names[:4]):
            with chip_cols[idx]:
                if st.button(f"👤 {pname}", key=f"{key}_chip_{pname}",
                             width="stretch"):
                    _load_profile(pname)
                    st.session_state[f"{key}_active_profile"] = pname
                    st.rerun()
        with chip_cols[min(len(names), 4)]:
            st.button("💾 저장", key=f"{key}_prof_save", on_click=_save,
                      width="stretch", help="입력한 정보를 저장해두고 나중에 불러올 수 있어요")
    else:
        st.markdown(
            '<div style="font-size:0.78rem;color:#9d7cc8;margin-bottom:6px;">'
            '💡 분석 후 이름 옆 저장 버튼으로 프로필을 저장할 수 있어요.</div>',
            unsafe_allow_html=True,
        )
        st.button("💾 저장", key=f"{key}_prof_save", on_click=_save, help="입력한 정보를 저장해두고 나중에 불러올 수 있어요")

    active = st.session_state.get(f"{key}_active_profile", "")
    if active and active in profiles:
        st.caption(f"현재: {active}  |  삭제하려면 아래 버튼을 누르세요.")
        st.button("🗑 삭제", key=f"{key}_prof_del", on_click=_delete)


def _profile_transfer_panel():
    """사이드바: 프로필 전체 내보내기/가져오기 (기기 간 이동용)"""
    with st.sidebar:
        st.markdown("### 📱 프로필 기기 이동")
        st.caption("다른 기기(아이폰 등)에서 프로필을 쓰려면 아래에서 복사 → 붙여넣기")

        profiles = st.session_state.get('_profiles_cache', _load_profiles())

        # 내보내기
        if profiles:
            export_str = json.dumps(profiles, ensure_ascii=False, indent=2)
            st.text_area("📤 내보내기 (전체 복사)", value=export_str,
                         height=160, key="prof_export_area")
        else:
            st.info("저장된 프로필이 없어요.")

        st.divider()

        # 가져오기
        import_str = st.text_area("📥 가져오기 (붙여넣기 후 버튼 클릭)",
                                   placeholder='{"홍길동": {...}, ...}',
                                   height=120, key="prof_import_area")
        if st.button("✅ 가져오기 적용", width="stretch"):
            try:
                imported = json.loads(import_str)
                if isinstance(imported, dict) and imported:
                    existing = st.session_state.get('_profiles_cache', {})
                    existing.update(imported)
                    st.session_state['_profiles_cache'] = existing
                    _save_profiles(existing)
                    st.success(f"{len(imported)}개 프로필을 가져왔어요!")
                    st.rerun()
                else:
                    st.error("올바른 프로필 형식이 아니에요.")
            except Exception:
                st.error("JSON 형식이 잘못됐어요. 다시 확인해주세요.")

        st.divider()
        st.caption(APP_VERSION)


# 지방시(地方時) 보정 – offset_minutes = round((경도 - 135) × 4)
_CITY_OFFSETS: dict[str, int] = {
    "선택 안함 (보정 없음)": 0,
    # ── 특별시 · 광역시 · 세종 ──────────────────────────
    "서울특별시":           -32,
    "부산광역시":           -24,
    "인천광역시":           -33,
    "대구광역시":           -26,
    "대전광역시":           -30,
    "광주광역시":           -33,
    "울산광역시":           -23,
    "세종특별자치시":       -31,
    # ── 경기도 ─────────────────────────────────────────
    "경기 수원":            -32,
    "경기 성남":            -31,
    "경기 고양":            -33,
    "경기 용인":            -31,
    "경기 부천":            -33,
    "경기 안산":            -33,
    "경기 안양":            -32,
    "경기 남양주":          -30,
    "경기 화성":            -33,
    "경기 평택":            -32,
    "경기 의정부":          -32,
    "경기 시흥":            -33,
    "경기 파주":            -33,
    "경기 김포":            -33,
    "경기 광명":            -33,
    "경기 광주":            -31,
    "경기 군포":            -32,
    "경기 하남":            -31,
    "경기 오산":            -32,
    "경기 이천":            -30,
    "경기 안성":            -31,
    "경기 의왕":            -32,
    "경기 양주":            -32,
    "경기 구리":            -31,
    "경기 포천":            -31,
    "경기 여주":            -29,
    "경기 동두천":          -32,
    "경기 가평":            -30,
    "경기 과천":            -32,
    "경기 연천":            -32,
    "경기 양평":            -30,
    # ── 강원도 ─────────────────────────────────────────
    "강원 춘천":            -29,
    "강원 원주":            -28,
    "강원 강릉":            -24,
    "강원 속초":            -26,
    "강원 삼척":            -23,
    "강원 동해":            -24,
    "강원 태백":            -24,
    "강원 홍천":            -28,
    "강원 횡성":            -28,
    "강원 영월":            -26,
    "강원 평창":            -26,
    "강원 정선":            -25,
    "강원 철원":            -31,
    "강원 화천":            -29,
    "강원 양구":            -28,
    "강원 인제":            -27,
    "강원 고성":            -26,
    "강원 양양":            -25,
    # ── 충청북도 ───────────────────────────────────────
    "충북 청주":            -30,
    "충북 충주":            -28,
    "충북 제천":            -27,
    "충북 보은":            -29,
    "충북 옥천":            -30,
    "충북 영동":            -29,
    "충북 증평":            -30,
    "충북 진천":            -30,
    "충북 괴산":            -29,
    "충북 음성":            -29,
    "충북 단양":            -26,
    # ── 충청남도 ───────────────────────────────────────
    "충남 천안":            -31,
    "충남 공주":            -32,
    "충남 보령":            -34,
    "충남 아산":            -32,
    "충남 서산":            -34,
    "충남 논산":            -32,
    "충남 계룡":            -31,
    "충남 당진":            -33,
    "충남 금산":            -30,
    "충남 부여":            -32,
    "충남 서천":            -33,
    "충남 청양":            -33,
    "충남 홍성":            -33,
    "충남 예산":            -33,
    "충남 태안":            -35,
    # ── 전라북도 ───────────────────────────────────────
    "전북 전주":            -31,
    "전북 군산":            -33,
    "전북 익산":            -32,
    "전북 정읍":            -33,
    "전북 남원":            -30,
    "전북 김제":            -33,
    "전북 완주":            -31,
    "전북 진안":            -30,
    "전북 무주":            -29,
    "전북 장수":            -30,
    "전북 임실":            -31,
    "전북 순창":            -31,
    "전북 고창":            -33,
    "전북 부안":            -33,
    # ── 전라남도 ───────────────────────────────────────
    "전남 목포":            -34,
    "전남 여수":            -29,
    "전남 순천":            -30,
    "전남 나주":            -33,
    "전남 광양":            -29,
    "전남 담양":            -32,
    "전남 곡성":            -31,
    "전남 구례":            -30,
    "전남 고흥":            -31,
    "전남 보성":            -32,
    "전남 화순":            -32,
    "전남 장흥":            -32,
    "전남 강진":            -33,
    "전남 해남":            -34,
    "전남 영암":            -33,
    "전남 무안":            -34,
    "전남 함평":            -34,
    "전남 영광":            -34,
    "전남 장성":            -33,
    "전남 완도":            -33,
    "전남 진도":            -35,
    "전남 신안":            -36,
    # ── 경상북도 ───────────────────────────────────────
    "경북 포항":            -22,
    "경북 경주":            -23,
    "경북 김천":            -28,
    "경북 안동":            -25,
    "경북 구미":            -26,
    "경북 영주":            -26,
    "경북 영천":            -24,
    "경북 상주":            -28,
    "경북 문경":            -27,
    "경북 경산":            -25,
    "경북 군위":            -26,
    "경북 의성":            -25,
    "경북 청송":            -24,
    "경북 영양":            -24,
    "경북 영덕":            -22,
    "경북 청도":            -25,
    "경북 고령":            -27,
    "경북 성주":            -27,
    "경북 칠곡":            -26,
    "경북 예천":            -26,
    "경북 봉화":            -25,
    "경북 울진":            -22,
    "경북 울릉도":          -17,
    # ── 경상남도 ───────────────────────────────────────
    "경남 창원":            -25,
    "경남 진주":            -28,
    "경남 통영":            -26,
    "경남 사천":            -28,
    "경남 김해":            -24,
    "경남 밀양":            -25,
    "경남 거제":            -25,
    "경남 양산":            -24,
    "경남 의령":            -27,
    "경남 함안":            -26,
    "경남 창녕":            -26,
    "경남 고성":            -27,
    "경남 남해":            -28,
    "경남 하동":            -29,
    "경남 산청":            -29,
    "경남 함양":            -29,
    "경남 거창":            -28,
    "경남 합천":            -27,
    # ── 제주 ───────────────────────────────────────────
    "제주 제주시":          -34,
    "제주 서귀포":          -34,
}


class InputError(Exception):
    """사용자 입력 오류 — 화면에 친절한 문구로만 보여줌"""


def _lunar_to_solar(year: int, month: int, day: int, is_leap: bool):
    """음력 → 양력 변환. 없는 날짜·윤달이면 InputError."""
    cal = KoreanLunarCalendar()
    ok = cal.setLunarDate(year, month, day, is_leap)
    if not ok:
        raise InputError(f"음력 {year}년 {month}월{'(윤달)' if is_leap else ''}에는 {day}일이 없어요. 날짜를 확인해주세요.")
    if is_leap and 'Intercalation' not in cal.LunarIsoFormat():
        raise InputError(f"음력 {year}년에는 윤{month}월이 없어요. '윤달' 체크를 해제해주세요.")
    y, m, d = map(int, cal.SolarIsoFormat().split('-'))
    return y, m, d


def person_form(key: str, title: str = "", default_gender: str = "남", narrow: bool = False):
    """한 사람의 생년월일 입력칸. narrow=True 는 두 사람을 나란히 놓는 궁합·재회용."""
    if title:
        st.markdown(f'<div class="sec-header">{title}</div>', unsafe_allow_html=True)
    st.session_state.setdefault(f"{key}_gender", default_gender)
    _now_year = datetime.now(_KST).year
    _time_help = "모르면 비워두고 아래 '시간 모름'을 체크하세요. 지역에 따라 실제 태양시로 자동 보정돼요."

    if narrow:
        name = st.text_input("이름", key=f"{key}_name", placeholder="홍길동")
        r1, r2 = st.columns(2)
        with r1:
            gender = st.radio("성별", ["남", "여"], horizontal=True, key=f"{key}_gender")
        with r2:
            cal_type = st.radio("달력", ["양력", "음력"], horizontal=True, key=f"{key}_caltype")
        d1, d2, d3 = st.columns([1.3, 1, 1])
        with d1:
            year = st.number_input("태어난 년도", 1900, _now_year, 1990, key=f"{key}_year")
        with d2:
            month = st.number_input("월", 1, 12, 1, key=f"{key}_month")
        with d3:
            day = st.number_input("일", 1, 31, 1, key=f"{key}_day")
        time_raw = st.text_input("태어난 시간 (예: 1745)", placeholder="1745 또는 17:45",
                                 key=f"{key}_time_raw", help=_time_help)
    else:
        a1, a2, a3 = st.columns([2, 1, 1])
        with a1:
            name = st.text_input("이름", key=f"{key}_name", placeholder="홍길동")
        with a2:
            gender = st.radio("성별", ["남", "여"], horizontal=True, key=f"{key}_gender")
        with a3:
            cal_type = st.radio("달력", ["양력", "음력"], horizontal=True, key=f"{key}_caltype")
        d1, d2, d3, d4 = st.columns([1.3, 1, 1, 1.7])
        with d1:
            year = st.number_input("태어난 년도", 1900, _now_year, 1990, key=f"{key}_year")
        with d2:
            month = st.number_input("월", 1, 12, 1, key=f"{key}_month")
        with d3:
            day = st.number_input("일", 1, 31, 1, key=f"{key}_day")
        with d4:
            time_raw = st.text_input("태어난 시간 (예: 1745)", placeholder="1745 또는 17:45",
                                     key=f"{key}_time_raw", help=_time_help)

    k1, k2 = st.columns(2)
    with k1:
        no_time = st.checkbox("시간 모름", key=f"{key}_notime")
    with k2:
        st.checkbox("윤달", key=f"{key}_isleap", help="음력 윤달 출생자만 체크 (음력 선택 시에만 적용)")
    st.radio("연애 상태", ["솔로", "연애중", "기혼·동거"], horizontal=True, key=f"{key}_relstatus")

    with st.expander("세부 설정 (태어난 지역 · 자시 기준)", expanded=False):
        _city_keys = list(_CITY_OFFSETS.keys())
        st.session_state.setdefault(f"{key}_city", "서울특별시")
        st.selectbox(
            "태어난 지역 (지방시 보정)",
            _city_keys,
            key=f"{key}_city",
            help="경도 차이로 생기는 표준시와 실제 태양시의 오차를 보정합니다 (최대 ±36분)",
        )
        st.checkbox(
            "밤 11시~자정 출생: 야자시(夜子時)로 보기", key=f"{key}_yajasi",
            help="기본(정자시)은 밤 11시부터 다음 날 일주로 봐요. 야자시를 쓰면 당일 일주를 유지하고 시간 천간만 다음 날 기준으로 봐요.",
        )

    hour, minute = 12, 0
    if not no_time:
        parsed = _parse_time(time_raw) if time_raw.strip() else None
        if parsed:
            hour, minute = parsed

    return name, gender, int(year), int(month), int(day), hour, minute


def _resolve_date(key: str):
    """session_state에서 날짜·시간 읽고, 음력이면 양력 변환. 잘못된 입력이면 InputError.
    반환: (solar_y, solar_m, solar_d, h, mn, no_time, cal_label, city_offset_min)
    city_offset_min은 get_saju()에 직접 전달해 apply_correction()이 정확히 한 번만 보정하게 함."""
    y = int(st.session_state.get(f"{key}_year", 1990))
    m = int(st.session_state.get(f"{key}_month", 1))
    d = int(st.session_state.get(f"{key}_day", 1))
    cal_type = st.session_state.get(f"{key}_caltype", "양력")
    is_leap  = st.session_state.get(f"{key}_isleap", False) and cal_type == "음력"
    no_time  = st.session_state.get(f"{key}_notime", False)
    _raw_t   = st.session_state.get(f"{key}_time_raw", "") or ""
    h, mn    = 12, 0
    if not no_time:
        if not _raw_t.strip():
            raise InputError("태어난 시간을 입력하거나 '시간 모름'을 체크해주세요.")
        _pt = _parse_time(_raw_t)
        if _pt is None:
            raise InputError(f"시간 '{_raw_t}'을(를) 읽을 수 없어요. 예: 1745 → 17시 45분, 0930 → 9시 30분")
        h, mn = _pt

    # 도시 선택 → get_saju()에 넘길 local_offset_min 결정
    city     = st.session_state.get(f"{key}_city", "서울특별시")
    city_off = _CITY_OFFSETS.get(city, -32)   # 기본 서울(-32)

    cal_label = "양력"
    if cal_type == "음력":
        sy, sm, sd = _lunar_to_solar(y, m, d, is_leap)
        cal_label = f"음력 {y}/{m}/{d}{'(윤)' if is_leap else ''} → 양력 {sy}/{sm}/{sd}"
        y, m, d = sy, sm, sd
    else:
        try:
            datetime(y, m, d)
        except ValueError:
            raise InputError(f"{y}년 {m}월에는 {d}일이 없어요. 날짜를 확인해주세요.")

    if not no_time and city != "선택 안함 (보정 없음)":
        sign = "+" if city_off > 0 else ""
        cal_label += f"  |  🌐 지방시 {city}({sign}{city_off}분)"
    if not no_time and st.session_state.get(f"{key}_yajasi", False):
        cal_label += "  |  야자시 적용"

    return y, m, d, h, mn, no_time, cal_label, city_off


def _calc_saju(key: str, y, m, d, h, mn, no_time, off):
    """get_saju + 시간 모름이면 시주 제외(3주 분석) — 가짜 12시 시주가 분석에 섞이지 않게"""
    pillars, corr_dt, corrections = get_saju(
        y, m, d, h, mn, local_offset_min=off,
        yajasi=bool(st.session_state.get(f"{key}_yajasi", False)),
    )
    if no_time:
        pillars = pillars[:3]
        corrections = []
    return pillars, corr_dt, corrections


def _show_calc_error(e: Exception):
    if isinstance(e, InputError):
        st.error(str(e))
    else:
        st.error("계산 중 문제가 생겼어요. 입력값을 확인하고 다시 시도해주세요.")
        print(f"[saju] calc error: {e!r}", file=sys.stderr)


def render_pillars_table(pillars, no_time=False):
    ilgan = pillars[2][0]
    gm    = get_gongmang(*pillars[2])
    order = [2, 1, 0] if no_time else [3, 2, 1, 0]
    hdrs  = ['일주', '월주', '년주'] if no_time else ['시주', '일주', '월주', '년주']
    subs  = ['日', '月', '年'] if no_time else ['時', '日', '月', '年']
    _pt_hwa_changed, _ = get_cheongan_hwa(pillars)

    _OH_BG     = {'목':'#bbf7d0','화':'#fecaca','토':'#fde68a','금':'#e2e8f0','수':'#bfdbfe'}
    _OH_BORDER = {'목':'#4ade80','화':'#f87171','토':'#fbbf24','금':'#94a3b8','수':'#60a5fa'}
    _OH_DIV    = {'목':'#86efac','화':'#fca5a5','토':'#fde68a','금':'#cbd5e1','수':'#93c5fd'}
    _TXT_MAIN  = '#111827'   # 큰 글자 (천간·지지)
    _TXT_SUB   = '#374151'   # 작은 설명 텍스트

    def _ss_g(i):
        g = pillars[i][0]
        return '일간' if i == 2 else get_sipseong(ilgan, OHAENG_IDX[g], g % 2)

    cols_html = ''
    for i, hdr, sub in zip(order, hdrs, subs):
        g, j    = pillars[i][0], pillars[i][1]
        oh_g    = OHAENG_NAMES[OHAENG_IDX[g]]
        oh_j    = OHAENG_NAMES[OHAENG_IDX_J[j]]
        _is_hwa = i in _pt_hwa_changed
        oh_g_disp = OHAENG_NAMES[_pt_hwa_changed[i]] if _is_hwa else oh_g
        bg      = _OH_BG.get(oh_g_disp, '#f1f5f9')
        bdc     = _OH_BORDER.get(oh_g_disp, '#cbd5e1')
        div_c   = _OH_DIV.get(oh_g_disp, '#e2e8f0')
        bg_j    = _OH_BG.get(oh_j, '#f1f5f9')
        bdc_j   = _OH_BORDER.get(oh_j, '#cbd5e1')
        is_ilju = (i == 2)
        border  = f'2px solid {bdc}' if is_ilju else f'1px solid {bdc}'
        shadow  = '0 2px 14px rgba(0,0,0,0.12)' if is_ilju else '0 1px 4px rgba(0,0,0,0.06)'
        ss_g    = _ss_g(i)
        ss_j    = get_sipseong(ilgan, OHAENG_IDX_J[j], JIJI_EUYANG[j])
        unsung  = get_12unsung(ilgan, j)
        jijg    = ' '.join(JIJANGAN[j])
        _nm     = _get_naeum(g, j)
        _nm_clr = _NAEUM_CLR.get(_nm[2], '#374151')
        gm_tag  = '<span style="font-size:0.75rem;background:rgba(255,100,100,0.25);color:#dc2626;border-radius:4px;padding:1px 5px;margin-left:3px;">공망</span>' if j in gm else ''
        _UNS_IC = {'장생':'🌱','목욕':'✨','관대':'🎓','건록':'💼','제왕':'👑',
                   '쇠':'🍃','병':'🌙','사':'🕊','묘':'🌿','절':'🌊','태':'🌸','양':'🌼'}
        _UNS_CL = {'장생':'#16a34a','목욕':'#7c3aed','관대':'#1d4ed8','건록':'#0369a1','제왕':'#dc2626',
                   '쇠':'#92400e','병':'#4b5563','사':'#374151','묘':'#065f46','절':'#1e40af','태':'#9333ea','양':'#d97706'}
        uns_icon = _UNS_IC.get(unsung, '')
        uns_clr  = _UNS_CL.get(unsung, _TXT_SUB)

        cols_html += f'''
        <div style="flex:1;min-width:0;padding:0 5px;">
          <div style="border:{border};border-radius:12px;overflow:hidden;
                      text-align:center;box-shadow:{shadow};height:100%;">
            <div style="background:{bg};padding:10px 8px 8px;">
              <div style="font-size:0.75rem;color:{_TXT_SUB};margin-bottom:6px;letter-spacing:0.05em;font-weight:700;">
                {hdr}<span style="opacity:0.6;font-size:0.75rem;">({sub})</span>
              </div>
              <div style="font-size:2rem;font-weight:800;color:{_TXT_MAIN};line-height:1;">
                {CHEONGAN[g]}
              </div>
              {'<div style="font-size:0.75rem;color:#86198f;font-weight:700;margin-top:1px;">⚗️합화→' + oh_g_disp + '</div>' if _is_hwa else ''}
              <div style="font-size:0.72rem;color:{_TXT_SUB};margin:2px 0 0;">{_tip(oh_g_disp)} · {_tip(ss_g)}</div>
            </div>
            <div style="background:{bg_j};padding:8px 8px 10px;border-top:1px solid {bdc_j};">
              <div style="font-size:1.6rem;line-height:1;">{_JIJI_EMOJI[j]}</div>
              <div style="font-size:1.4rem;font-weight:700;color:{_TXT_MAIN};line-height:1.1;">{JIJI[j]}{gm_tag}</div>
              <div style="font-size:0.72rem;color:{_TXT_SUB};margin-top:3px;">{_tip(oh_j)} · {_tip(ss_j)}</div>
              <div style="margin-top:6px;border-top:1px solid {bdc_j};padding-top:5px;">
                <div style="font-size:0.72rem;color:{uns_clr};font-weight:700;margin-bottom:2px;">{uns_icon} {_tip(unsung)}</div>
                <div style="font-size:0.75rem;color:{_TXT_SUB};opacity:0.8;letter-spacing:0.03em;">{jijg}</div>
                <div style="font-size:0.75rem;color:{_nm_clr};font-weight:600;margin-top:3px;">{_nm[1]}</div>
              </div>
            </div>
          </div>
        </div>'''

    _pillar_html = (
        f'<div style="overflow-x:auto;-webkit-overflow-scrolling:touch;">'
        f'<div style="display:flex;gap:0;width:100%;align-items:stretch;">'
        f'{cols_html}</div></div>'
    )
    try:
        st.html(_pillar_html)
    except AttributeError:
        st.markdown(_pillar_html, unsafe_allow_html=True)
    _rel_chips = _get_pillar_relations(pillars, no_time=no_time)
    if _rel_chips:
        _rel_html = '<div style="display:flex;flex-wrap:wrap;gap:5px;margin:6px 0 2px;">'
        for _rtag, _rnm, _rtc, _rbg, _rbd in _rel_chips:
            _rel_html += (
                f'<span style="background:{_rbg};border:1px solid {_rbd};color:{_rtc};'
                f'padding:2px 10px;border-radius:10px;font-size:0.72rem;font-weight:700;">'
                f'{_rtag} {_rnm}</span>'
            )
        _rel_html += '</div>'
        try:
            st.html(_rel_html)
        except AttributeError:
            st.markdown(_rel_html, unsafe_allow_html=True)


def _check_gyeok_success(pillars):
    gyeok_name, yong_oh, _ = get_gyeokguk(pillars)
    mj    = pillars[1][1]
    jijis = [p[1] for p in pillars]
    CHUNG_J = {0:6,1:7,2:8,3:9,4:10,5:11,6:0,7:1,8:2,9:3,10:4,11:5}
    pillar_nm = ['년','월','일','시']
    mj_chung = CHUNG_J[mj]
    if mj_chung in jijis:
        pos = pillar_nm[jijis.index(mj_chung)]
        return '패격', f'월지 {JIJI[mj]}가 {pos}지 {JIJI[mj_chung]}와 충(沖) — 격이 흔들림'
    oa = analyze_ohaeng(pillars)
    yong_nm  = OHAENG_NAMES[yong_oh]
    enemy_oh = (yong_oh + 3) % 5
    enemy_nm = OHAENG_NAMES[enemy_oh]
    if oa.get(yong_nm, 0) == 0 and oa.get(enemy_nm, 0) >= 2:
        return '패격', f'용신({yong_nm})이 없고 {enemy_nm}이 강해 격이 손상됨'
    return '성격', f'{gyeok_name} 구조가 온전히 성립됨'


def _make_saju_summary(name, pillars, corr_dt, gender, no_time=False, cal_label="양력") -> str:
    ilgan = pillars[2][0]
    dt_str = corr_dt.strftime('%Y년 %m월 %d일')
    if not no_time:
        dt_str += corr_dt.strftime(' %H시 %M분')

    strength    = judge_strength(pillars)
    gyeok_name, _, ki_list = get_gyeokguk(pillars)
    _, ya_name, _, _, _    = get_yongshin(pillars)
    ki_names    = [OHAENG_NAMES[k] for k in ki_list]
    oa          = analyze_ohaeng(pillars)
    gm          = get_gongmang(*pillars[2])
    gil, hyung  = check_sal(pillars)

    order = [2, 1, 0] if no_time else [3, 2, 1, 0]
    hdrs  = ['일주', '월주', '년주'] if no_time else ['시주', '일주', '월주', '년주']

    sep = '━' * 38
    lines = [sep, f'  {name}님의 사주팔자 분석', sep, '']
    lines += [f'생년월일: {dt_str} ({cal_label})', f'성별:     {gender}', '']

    lines.append('─── 사주 기둥 ───')
    lines.append('  ' + '   '.join(f'[{h}]' for h in hdrs))
    lines.append('  ' + '   '.join(f' {CHEONGAN[pillars[i][0]]}{JIJI[pillars[i][1]]} ' for i in order))
    lines.append('')

    lines.append('─── 십성 · 십이운성 ───')
    for i, hdr in zip(order, hdrs):
        g, j = pillars[i]
        ss_g = '일간' if i == 2 else get_sipseong(ilgan, OHAENG_IDX[g], g % 2)
        ss_j = get_sipseong(ilgan, OHAENG_IDX_J[j], JIJI_EUYANG[j])
        unsung = get_12unsung(ilgan, j)
        lines.append(f'  {hdr}: 천간 {ss_g} / 지지 {ss_j} / {unsung}')
    lines.append('')

    lines.append('─── 오행 분포 ───')
    oh_str = '  '.join(f'{k} {v}개' for k, v in oa.items() if v)
    lines.append(f'  {oh_str}')
    lines.append('')

    lines.append('─── 핵심 정보 ───')
    lines += [
        f'  신강/신약: {strength}',
        f'  格局:      {gyeok_name}',
        f'  용신(用神): {ya_name}',
        f'  기신(忌神): {", ".join(ki_names) if ki_names else "없음"}',
    ]
    if gm:
        lines.append(f'  공망(空亡): {"·".join(JIJI[x] for x in sorted(gm))}')
    lines.append('')

    if gil:
        lines.append('─── 길신(吉神) ───')
        lines.extend(f'  · {g}' for g in gil)
        lines.append('')
    if hyung:
        lines.append('─── 흉신(凶神) ───')
        lines.extend(f'  · {h}' for h in hyung)
        lines.append('')

    today = datetime.now(_KST).strftime('%Y-%m-%d')
    lines += [sep, f'  생성: {today}  |  사주팔자 앱 {APP_VERSION}', sep]
    return '\n'.join(lines)


def _make_saju_basic(name, pillars, corr_dt, gender, no_time=False, cal_label="양력") -> str:
    """AI에게 넘길 '객관적 기본 정보'만 — 격국·용신·신강약 등 앱의 해석은 전부 제외.
    외부 AI가 자기 방식대로 해석할 수 있도록, 사주팔자만 못박아 전달한다."""
    ilgan = pillars[2][0]
    il_oh = OHAENG_NAMES[OHAENG_IDX[ilgan]]
    dt_str = corr_dt.strftime('%Y년 %m월 %d일')
    if not no_time:
        dt_str += corr_dt.strftime(' %H시 %M분')

    # 사주팔자 (년주→시주 순, 시주 없으면 제외)
    order = [0, 1, 2] if no_time else [0, 1, 2, 3]
    hdrs  = ['년주', '월주', '일주'] if no_time else ['년주', '월주', '일주', '시주']
    pil_str = ' · '.join(f'{h} {CHEONGAN[pillars[i][0]]}{JIJI[pillars[i][1]]}' for i, h in zip(order, hdrs))

    # 십성·십이운성 (년주→시주)
    ss_parts = []
    for i, h in zip(order, hdrs):
        g, j = pillars[i]
        ss_g = '일간' if i == 2 else get_sipseong(ilgan, OHAENG_IDX[g], g % 2)
        ss_j = get_sipseong(ilgan, OHAENG_IDX_J[j], JIJI_EUYANG[j])
        ss_parts.append(f'{h}(천간 {ss_g}/지지 {ss_j}/{get_12unsung(ilgan, j)})')

    # 오행 분포 (여덟 글자 단순 집계 — 가중치 없는 객관 카운트)
    oh_cnt = {k: 0 for k in OHAENG_NAMES}
    for i in order:
        g, j = pillars[i]
        oh_cnt[OHAENG_G[g]] += 1
        oh_cnt[OHAENG_J[j]] += 1
    oh_str = ' '.join(f'{k}{oh_cnt[k]}개' for k in OHAENG_NAMES if oh_cnt[k])

    gm = get_gongmang(*pillars[2])
    gil, hyung = check_sal(pillars)

    lines = [
        f'- 성별: {gender}',
        f'- 생년월일시: {dt_str} ({cal_label}, 지방시·절입 보정 적용된 기준시각)',
        f'- 사주팔자: {pil_str}',
        f'- 일간(나 자신): {CHEONGAN[ilgan]}({il_oh})',
        f'- 십성·십이운성: {", ".join(ss_parts)}',
        f'- 오행 분포: {oh_str}',
    ]
    if gm:
        lines.append(f'- 공망: {"·".join(JIJI[x] for x in sorted(gm))}')
    if gil:
        lines.append(f'- 길신(신살): {", ".join(gil)}')
    if hyung:
        lines.append(f'- 흉신(신살): {", ".join(hyung)}')
    if no_time:
        lines.append('- ※ 태어난 시간을 몰라 시주(時柱)는 제외했어요.')
    return '\n'.join(lines)



def _make_saju_html(name, pillars, corr_dt, gender, no_time=False, cal_label="양력") -> str:
    ilgan   = pillars[2][0]
    dt_str  = corr_dt.strftime('%Y년 %m월 %d일')
    if not no_time:
        dt_str += corr_dt.strftime(' %H시 %M분')

    strength        = judge_strength(pillars)
    gyeok_name, _, ki_list = get_gyeokguk(pillars)
    _, ya_name, _, _, _    = get_yongshin(pillars)
    ki_names        = [OHAENG_NAMES[k] for k in ki_list]
    oa              = analyze_ohaeng(pillars)
    gm              = get_gongmang(*pillars[2])
    gil, hyung      = check_sal(pillars)
    today           = datetime.now(_KST).strftime('%Y-%m-%d')

    order = [2, 1, 0] if no_time else [3, 2, 1, 0]
    hdrs  = ['일주', '월주', '년주'] if no_time else ['시주', '일주', '월주', '년주']

    _OH_CLR    = {'목': '#16a34a', '화': '#dc2626', '토': '#b45309', '금': '#475569', '수': '#1d4ed8'}
    _NM_CLR    = {'목': '#15803d', '화': '#dc2626', '토': '#b45309', '금': '#4b5563', '수': '#1d4ed8'}

    # 기둥 카드
    col_cards = ''
    for idx, hdr in zip(order, hdrs):
        g, j    = pillars[idx]
        ss_g    = '일간' if idx == 2 else get_sipseong(ilgan, OHAENG_IDX[g], g % 2)
        ss_j    = get_sipseong(ilgan, OHAENG_IDX_J[j], JIJI_EUYANG[j])
        unsung  = get_12unsung(ilgan, j)
        nm      = _get_naeum(g, j)
        nm_clr  = _NM_CLR.get(nm[2], '#374151')
        jijg    = ' '.join(JIJANGAN[j])
        gm_mark = ' ⬛' if j in gm else ''
        g_clr   = _OH_CLR.get(OHAENG_G[g], '#374151')
        j_clr   = _OH_CLR.get(OHAENG_J[j], '#374151')
        is_il   = (idx == 2)
        bg  = 'linear-gradient(135deg,#fdf4ff,#ede9fe)' if is_il else '#f8fafc'
        bd  = '2px solid #8b5cf6' if is_il else '1px solid #e2e8f0'
        col_cards += (
            '<div style="flex:1;min-width:0;border:' + bd + ';border-radius:12px;'
            'background:' + bg + ';padding:12px 8px;text-align:center;">'
            '<div style="font-size:0.7rem;font-weight:700;color:#6b7280;margin-bottom:6px;">' + hdr + '</div>'
            '<div style="font-size:2rem;font-weight:900;letter-spacing:0.05em;">'
            '<span style="color:' + g_clr + ';">' + CHEONGAN[g] + '</span>'
            '<span style="color:' + j_clr + ';">' + JIJI[j] + gm_mark + '</span></div>'
            '<div style="font-size:0.7rem;color:#6b7280;margin:4px 0 2px;">'
            + OHAENG_G[g] + '(' + ss_g + ') / ' + OHAENG_J[j] + '(' + ss_j + ')</div>'
            '<div style="font-size:0.72rem;color:#9ca3af;">' + unsung + '</div>'
            '<div style="font-size:0.72rem;color:#9ca3af;margin-top:2px;">' + jijg + '</div>'
            '<div style="font-size:0.72rem;color:' + nm_clr + ';font-weight:600;margin-top:3px;">' + nm[1] + '</div>'
            + ('<div style="font-size:0.75rem;color:#6b7280;margin-top:4px;line-height:1.5;text-align:left;padding:4px 6px;background:#f8fafc;border-radius:6px;">' + nm[4] + '</div>' if len(nm) > 4 and nm[4] else '')
            + '</div>'
        )
    pillars_html = '<div style="display:flex;gap:8px;margin:12px 0;">' + col_cards + '</div>'

    # 오행 분포
    total_oh = sum(oa.values()) or 1
    oh_bars  = ''
    for oh_name, cnt in oa.items():
        if not cnt:
            continue
        pct = cnt / total_oh * 100
        clr = _OH_CLR.get(oh_name, '#374151')
        oh_bars += (
            '<div style="display:flex;align-items:center;margin-bottom:4px;">'
            '<span style="width:24px;font-size:0.75rem;font-weight:700;color:' + clr + ';">' + oh_name + '</span>'
            '<div style="flex:1;background:#e5e7eb;border-radius:4px;height:10px;margin:0 8px;">'
            '<div style="width:' + f'{pct:.0f}' + '%;background:' + clr + ';height:10px;border-radius:4px;"></div></div>'
            '<span style="font-size:0.72rem;color:#374151;">' + str(cnt) + '개</span>'
            '</div>'
        )

    # 핵심 정보
    gm_str    = '·'.join(JIJI[x] for x in sorted(gm)) if gm else '없음'
    core_rows = [
        ('신강/신약', strength),
        ('格局', gyeok_name),
        ('용신(用神)', ya_name),
        ('기신(忌神)', ', '.join(ki_names) if ki_names else '없음'),
        ('공망(空亡)', gm_str),
    ]
    core_html = ''.join(
        '<tr><td style="padding:5px 10px;font-weight:600;color:#374151;background:#f3f4f6;'
        'border:1px solid #e5e7eb;width:120px;">' + k + '</td>'
        '<td style="padding:5px 12px;border:1px solid #e5e7eb;">' + v + '</td></tr>'
        for k, v in core_rows
    )

    # 신살
    sal_html = ''
    if gil:
        sal_html += '<div style="margin-top:8px;"><b style="color:#16a34a;">✨ 길신:</b> ' + ', '.join(gil) + '</div>'
    if hyung:
        sal_html += '<div style="margin-top:4px;"><b style="color:#dc2626;">⚠ 흉살:</b> ' + ', '.join(hyung) + '</div>'
    sal_section = (
        '<div class="section-title">🎯 신살</div>'
        '<div style="font-size:0.85rem;">' + sal_html + '</div>'
    ) if sal_html else ''

    css = (
        '@media print {'
        '  body { -webkit-print-color-adjust: exact; print-color-adjust: exact; }'
        '  .no-print { display: none; }'
        '}'
        'body {'
        "  font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', 'Noto Sans KR', sans-serif;"
        '  background: #f9fafb; margin: 0; padding: 24px; color: #111827;'
        '}'
        '.card {'
        '  background: #fff; border-radius: 16px;'
        '  box-shadow: 0 2px 12px rgba(0,0,0,0.08);'
        '  padding: 24px 28px; max-width: 720px; margin: 0 auto;'
        '}'
        '.title {'
        '  font-size: 1.5rem; font-weight: 900;'
        '  background: linear-gradient(135deg, #6d28d9, #a855f7);'
        '  -webkit-background-clip: text; -webkit-text-fill-color: transparent;'
        '  margin-bottom: 4px;'
        '}'
        '.subtitle { font-size: 0.88rem; color: #6b7280; margin-bottom: 18px; }'
        '.section-title {'
        '  font-size: 0.78rem; font-weight: 700; color: #7c3aed;'
        '  letter-spacing: 0.05em; margin: 18px 0 8px;'
        '  border-bottom: 1px solid #ede9fe; padding-bottom: 4px;'
        '}'
        'table { border-collapse: collapse; width: 100%; }'
        '.footer {'
        '  font-size: 0.68rem; color: #9ca3af; text-align: center;'
        '  margin-top: 24px; border-top: 1px solid #e5e7eb; padding-top: 10px;'
        '}'
        '.print-btn {'
        '  display: inline-block; margin-bottom: 16px; padding: 8px 20px;'
        '  background: #7c3aed; color: #fff; border: none; border-radius: 8px;'
        '  font-size: 0.9rem; cursor: pointer; font-family: inherit;'
        '}'
    )

    html = (
        '<!DOCTYPE html>\n<html lang="ko">\n<head>\n'
        '<meta charset="UTF-8">\n'
        '<title>' + name + '님의 사주팔자</title>\n'
        '<style>' + css + '</style>\n'
        '</head>\n<body>\n'
        '<div class="no-print" style="max-width:720px;margin:0 auto 12px;">'
        '<button class="print-btn" onclick="window.print()">🖨️ 인쇄 / PDF 저장</button>'
        '</div>\n'
        '<div class="card">\n'
        '<div class="title">🔮 ' + name + '님의 사주팔자</div>\n'
        '<div class="subtitle">생년월일: ' + dt_str + ' (' + cal_label + ') &nbsp;|&nbsp; 성별: ' + gender + '</div>\n'
        '<div class="section-title">📌 사주 기둥</div>\n'
        + pillars_html + '\n'
        '<div class="section-title">🌿 오행 분포</div>\n'
        '<div style="margin:8px 0 4px;">' + oh_bars + '</div>\n'
        '<div class="section-title">⭐ 핵심 정보</div>\n'
        '<table style="margin:8px 0;">' + core_html + '</table>\n'
        + sal_section + '\n'
        '<div class="footer">생성일: ' + today + ' &nbsp;|&nbsp; 사주팔자 앱</div>\n'
        '</div>\n</body>\n</html>'
    )
    return html


_GYEOK_DESC = {
    '비견격': '동료·형제 기운이 강한 독립 추진형',
    '겁재격': '경쟁·도전 기운이 강한 승부사형',
    '식신격': '창의·표현 기운이 강한 재능형',
    '상관격': '개성·예술 기운이 강한 자유 창작형',
    '편재격': '활동·재물 기운이 강한 사업가형',
    '정재격': '안정·현실 기운이 강한 현실 관리형',
    '편관격': '도전·극복 기운이 강한 리더·승부형',
    '정관격': '원칙·질서 기운이 강한 관료·전문가형',
    '편인격': '직관·학문 기운이 강한 연구가형',
    '정인격': '인성·학습 기운이 강한 학자·멘토형',
    '종격':   '한 기운에 모두 따르는 극단형 사주',
    '화격':   '천간 합화로 오행이 변환된 특수 사주',
}

def _card_head(name, pillars, corr_dt, corrections, no_time, cal_label, gil, hyung):
    """이름 · 기준 시각 · 명식표 · 특징 칩."""
    yj = pillars[0][1]
    st.markdown(
        f'<div style="font-size:1.3rem;font-weight:800;color:#4c1d95;margin-bottom:4px;">'
        f'{name}님의 사주팔자</div>',
        unsafe_allow_html=True,
    )
    hm_str = corr_dt.strftime('%Y-%m-%d %H:%M')
    if no_time:
        cap = f"{cal_label}  |  태어난 시간을 몰라 시주(時柱) 없이 년·월·일 세 기둥으로 분석했어요"
    else:
        cap = f"실제 태양시 기준: {hm_str}  ({', '.join(corrections)})" if corrections else f"기준 시각: {hm_str}"
        if cal_label != "양력":
            cap += f"  |  {cal_label}"
    st.caption(cap)

    render_pillars_table(pillars, no_time=no_time)

    # 특징 칩 — 보라(중립) · 초록(좋음) · 빨강(주의)
    gm = get_gongmang(*pillars[2])
    chips = f'<div class="chips"><span class="chip">{_JIJI_EMOJI[yj]} {ANIMALS[yj]}띠</span>'
    if [j for i, (g, j) in enumerate(pillars) if j in gm and i != 2]:
        gm_str = ' '.join(JIJI[x] for x in sorted(gm))
        chips += f'<span class="chip warn">공망 {gm_str}</span>'
    for _hy_nm, _hy_kind, _ in get_jiji_hyeong(pillars):
        chips += f'<span class="chip warn">{_hy_nm}</span>'
    _keuk_seen = set()
    for keuk_nm, oh_rel, keuk_desc in _find_cheongan_keuk(pillars):
        if keuk_nm in _keuk_seen:
            continue
        _keuk_seen.add(keuk_nm)
        chips += f'<span class="chip" title="{oh_rel} | {keuk_desc}">{keuk_nm}</span>'
    _hwa_changed, _hwa_labels = get_cheongan_hwa(pillars)
    for _hl in _hwa_labels:
        chips += f'<span class="chip">{_hl}</span>'
    _gsp, _gsp_reason = _check_gyeok_success(pillars)
    _gsp_cls = 'good' if _gsp == '성격' else 'warn'
    chips += f'<span class="chip {_gsp_cls}" title="{_gsp_reason}">{_gsp}</span>'
    _clarity, _clarity_reason = get_gyeok_clarity(pillars)
    _cl_cls = ' good' if _clarity == '청격(淸格)' else ' warn' if _clarity == '탁격(濁格)' else ''
    chips += f'<span class="chip{_cl_cls}" title="{_clarity_reason}">{_clarity}</span>'
    chips += '</div>'
    if gil:
        chips += (f'<div class="chip-line"><b style="color:#166534;">길신 {len(gil)}</b> &nbsp;'
                  + ' · '.join(gil) + '</div>')
    if hyung:
        chips += (f'<div class="chip-line"><b style="color:#b91c1c;">흉살 {len(hyung)}</b> &nbsp;'
                  + ' · '.join(hyung) + '</div>')
    st.markdown(chips, unsafe_allow_html=True)


def _card_gauge(_str8, _str_ratio):
    """신약 ↔ 신강 게이지. 가운데 진한 구간(42~58%)이 중화."""
    _pct_val = _str_ratio * 100
    st.markdown(
        f'<div class="card">'
        f'<div style="display:flex;align-items:center;margin-bottom:9px;">'
        f'<span class="card-lbl" style="margin:0;">일간 강도 '
        f'<span style="font-weight:400;">(신약 ↔ 신강)</span></span>'
        f'<span style="margin-left:auto;font-size:0.9rem;font-weight:800;color:#4c1d95;">'
        f'{_str8}&nbsp;<span style="font-weight:400;font-size:0.75rem;color:#8b77b8;">({_pct_val:.0f}%)</span></span>'
        f'</div>'
        f'<div style="position:relative;height:12px;background:#ede9fe;border-radius:6px;">'
        f'<div style="position:absolute;left:42%;width:16%;top:0;bottom:0;background:#c4b5fd;"></div>'
        f'<div style="position:absolute;left:{_pct_val:.1f}%;top:-5px;width:5px;height:22px;'
        f'background:#4c1d95;border-radius:3px;transform:translateX(-50%);"></div>'
        f'</div>'
        # 눈금 글자는 실제 판정 구간(18·30·42·58·70·82%)의 가운데에 배치
        f'<div style="position:relative;height:16px;font-size:0.72rem;color:#a99cc9;margin-top:5px;">'
        + ''.join(
            f'<span style="position:absolute;left:{_lp}%;transform:translateX(-50%);white-space:nowrap;{_ls}">{_lt}</span>'
            for _lt, _lp, _ls in [('극약', 6, ''), ('태약', 24, ''), ('신약', 36, ''),
                                  ('중화', 50, 'color:#6d28d9;font-weight:700;'),
                                  ('신강', 64, ''), ('태강', 76, ''), ('극왕', 93, '')]
        )
        + f'</div></div>',
        unsafe_allow_html=True,
    )


def _card_gyeok(pillars):
    """격국 · 용신 · 기신 한눈에."""
    _gk_name, _gk_yoh, _gk_ki = get_gyeokguk(pillars)
    _, _ys_name, _ys_basis, _, _ = get_yongshin(pillars)
    _ys_basis_txt = ('조후 우선 — 온도가 크게 치우친 사주' if _ys_basis == '조후(調候)'
                     else '억부 기준 + 계절 온도 보정' if '+조후' in _ys_basis
                     else '억부(강약) 기준')
    _gk_desc  = _GYEOK_DESC.get(_gk_name, '사주 구조의 핵심 유형')
    _ys_oh    = OHAENG_NAMES[_gk_yoh]
    _ki_ohs   = [OHAENG_NAMES[k] for k in _gk_ki]
    _OH_EMO   = {'목': '🌿', '화': '🔥', '토': '🏔️', '금': '💎', '수': '💧'}
    _ys_emo   = _OH_EMO.get(_ys_oh, '')
    _ki_str   = ' · '.join(f"{_OH_EMO.get(k,'')} {k}" for k in _ki_ohs) if _ki_ohs else '없음'
    st.markdown(
        f'<div class="card">'
        f'<div style="display:flex;flex-wrap:wrap;gap:12px;align-items:flex-start;">'
        f'<div style="flex:1;min-width:150px;">'
        f'<div class="card-lbl">격국 · 사주 구조 유형</div>'
        f'<div style="font-size:0.95rem;font-weight:800;color:#2d2250;">{_gk_name}</div>'
        f'<div style="font-size:0.75rem;color:#6b5a99;margin-top:2px;">{_gk_desc}</div>'
        f'</div>'
        f'<div style="flex:1;min-width:120px;">'
        f'<div class="card-lbl">용신 · 내게 좋은 기운</div>'
        f'<div style="font-size:0.95rem;font-weight:800;color:#166534;">{_ys_emo} {_ys_oh}</div>'
        f'<div style="font-size:0.75rem;color:#6b5a99;margin-top:2px;">{_ys_basis_txt} · 이 기운이 강할 때 길운</div>'
        f'</div>'
        f'<div style="flex:1;min-width:120px;">'
        f'<div class="card-lbl">기신 · 조심할 기운</div>'
        f'<div style="font-size:0.95rem;font-weight:800;color:#b91c1c;">{_ki_str}</div>'
        f'<div style="font-size:0.75rem;color:#6b5a99;margin-top:2px;">이 기운이 강할 때 주의</div>'
        f'</div>'
        f'</div></div>',
        unsafe_allow_html=True,
    )


def _card_now(pillars, daeun, start_age):
    """올해 · 현재 대운 한 줄 요약 + 오늘 일진."""
    try:
        _ty = datetime.now(_KST).year
        _tyg, _tyj = _year_pillar(_ty)
        _ty_ss = get_sipseong(pillars[2][0], OHAENG_IDX[_tyg], _tyg % 2)
        _ty_ohs = {OHAENG_NAMES[OHAENG_IDX[_tyg]], OHAENG_NAMES[OHAENG_IDX_J[_tyj]]}
        _ya_s, _ki_s = get_yongki(pillars)
        _ki_hit = _ty_ohs & set(_ki_s)
        if _ya_s in _ty_ohs and not _ki_hit:
            _ty_msg, _ty_clr = f'용신({_ya_s})이 들어오는 해 — 적극적으로 움직여도 좋아요', '#166534'
        elif _ya_s in _ty_ohs:
            _ty_msg, _ty_clr = f'용신({_ya_s})과 기신({"·".join(sorted(_ki_hit))})이 함께 — 기회와 부담이 같이 와요', '#5b21b6'
        elif _ki_hit:
            _ty_msg, _ty_clr = f'기신({"·".join(sorted(_ki_hit))})이 들어오는 해 — 무리한 확장은 자제', '#b91c1c'
        else:
            _ty_msg, _ty_clr = '용신·기신 어느 쪽도 크지 않은 무난한 해', '#4b4468'
        _cur_dw = [d for d in daeun if d[1] <= _ty]
        if _cur_dw:
            _da, _dyr, _ddg, _ddj = _cur_dw[-1]
            _dw_txt = f'{CHEONGAN[_ddg]}{JIJI[_ddj]} 대운 ({_da}세~, {_dyr}년~)'
        else:
            _dw_txt = f'대운 시작 전 ({start_age}세부터)'
        st.markdown(
            f'<div style="background:#fff;border:1px solid #e3dcf5;border-radius:12px;'
            f'padding:10px 16px;margin:8px 0 4px;font-size:0.85rem;color:#2d2250;line-height:1.7;">'
            f'<b>{_ty}년 {CHEONGAN[_tyg]}{JIJI[_tyj]}년</b> · {_ty_ss}운 — '
            f'<span style="color:{_ty_clr};font-weight:700;">{_ty_msg}</span><br>'
            f'<b>현재 대운</b> · {_dw_txt}'
            f'</div>',
            unsafe_allow_html=True,
        )
    except Exception:
        pass

    # ── 오늘의 일진 미니 카드 ─────────────────────────────────
    _today = datetime.now(_KST)
    try:
        _dg, _dj = get_ilchin(_today.year, _today.month, _today.day)
        _ya, _ki = get_yongki(pillars)
        _dg_oh = OHAENG_NAMES[OHAENG_IDX[_dg]]
        _dj_oh = OHAENG_NAMES[OHAENG_IDX_J[_dj]]
        # 판정은 엔진의 ilchin_grade 한 곳에서 — 달력 칸·일진 해설과 같은 기준
        _ig = ilchin_grade(pillars, _dg, _dj)
        _grade = _ig['grade']
        _ki_txt = '·'.join(_ig['ki_in'])
        _gc, _gbg, _gbd = '#5b21b6', '#f5f0ff', '#ddd4f8'
        if _grade in ('대길', '길일'):
            _gc, _gbg, _gbd = '#166534', '#f0fdf4', '#bbf7d0'
            _gmsg = f'용신({_ya}) 기운이 들어오는 날 — 미뤄둔 일을 움직이기 좋아요'
        elif _grade == '흉일':
            _gc, _gbg, _gbd = '#b91c1c', '#fef2f2', '#fecaca'
            _gmsg = f'기신({_ki_txt}) 기운이 강한 날 — 큰 결정은 미루세요'
        elif _grade == '주의':
            _gmsg = f'기신({_ki_txt}) 기운이 들어오는 날 — 무리하지 말고 평소대로'
        elif _grade == '합일':
            _gmsg = '인연·만남에 좋은 날'
        elif _grade == '충일':
            _gmsg = '변화·이동이 생기기 쉬운 날'
        else:
            _gmsg = '평온하게 흘러가는 날'

        st.markdown(
            f'<div style="background:{_gbg};border:1px solid {_gbd};border-radius:12px;'
            f'padding:12px 16px;margin:10px 0;display:flex;align-items:center;gap:14px;">'
            f'<div style="text-align:center;min-width:52px;">'
            f'  <div style="font-size:1.3rem;font-weight:800;color:{_gc};">'
            f'    {CHEONGAN[_dg]}{JIJI[_dj]}</div>'
            f'  <div style="font-size:0.72rem;color:{_gc};opacity:0.7;">오늘 일진</div>'
            f'</div>'
            f'<div style="flex:1;">'
            f'  <span style="background:{_gc};color:#fff;font-size:0.72rem;font-weight:700;'
            f'    border-radius:6px;padding:2px 8px;margin-right:6px;">{_grade}</span>'
            f'  <span style="font-size:0.88rem;color:{_gc};font-weight:600;">{_gmsg}</span>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    except Exception:
        pass


def render_saju_card(name, pillars, corr_dt, corrections, gender, year,
                     expanded=True, no_time=False, cal_label="양력", card_id="main", rel_status='솔로',
                     compact=False, skip_summary=False):
    """한 사람의 사주 결과.

    compact=True      : 명식 요약 + 강약 + 격국만 (궁합·재회에서 두 사람을 나란히 볼 때)
    skip_summary=True : 맨 위 명식 요약 생략 (이미 위에서 보여준 경우)
    """
    is_male = gender == '남'
    gil, hyung = check_sal(pillars)

    if not skip_summary:
        _card_head(name, pillars, corr_dt, corrections, no_time, cal_label, gil, hyung)
    _str8, _str_ratio = get_strength_detail(pillars)
    if compact:
        _card_gauge(_str8, _str_ratio)
        _card_gyeok(pillars)
        return

    _gm = get_gongmang(*pillars[2])
    _gm_hits = [(i, p[1]) for i, p in enumerate(pillars) if p[1] in _gm]
    _hy_list = get_jiji_hyeong(pillars)
    start_age, forward, daeun = get_daewoon(pillars, corr_dt, is_male)
    _secs = _split_saju_text(analyze_saju(name, pillars, gil, hyung, gender))

    t_sum, t_me, t_luck, t_pro = st.tabs(["한눈에", "나", "운세", "전문가용"])

    # ── 한눈에: 강약 · 격국 · 지금 운 ────────────────────────────
    with t_sum:
        _card_gauge(_str8, _str_ratio)
        _card_gyeok(pillars)
        _card_now(pillars, daeun, start_age)
        st.caption("자세한 풀이는 위쪽 '나' · '운세' 탭에서 볼 수 있어요.")
        with st.expander("저장 · AI 상담용 복사", expanded=False):
            _summary  = _make_saju_summary(name, pillars, corr_dt, gender, no_time, cal_label)
            _html_doc = _make_saju_html(name, pillars, corr_dt, gender, no_time, cal_label)
            _dl_col1, _dl_col2 = st.columns(2)
            _dl_col1.download_button(
                label="텍스트 저장 (.txt)",
                data=_summary.encode('utf-8'),
                file_name=f"{name}_사주분석_{datetime.now(_KST).strftime('%Y%m%d')}.txt",
                mime="text/plain; charset=utf-8",
                key=f"dl_saju_{card_id}",
                width="stretch",
            )
            _dl_col2.download_button(
                label="명식 저장 (.html)",
                data=_html_doc.encode('utf-8'),
                file_name=f"{name}_명식_{datetime.now(_KST).strftime('%Y%m%d')}.html",
                mime="text/html; charset=utf-8",
                key=f"dl_html_{card_id}",
                width="stretch",
            )
            st.caption("아래 글을 복사해 클로드·제미나이에 붙여넣으면, AI가 내 사주를 기억한 채 인사해요. "
                       "그다음부터 궁금한 걸 대화하듯 물어보면 됩니다.")
            _basic = _make_saju_basic(name, pillars, corr_dt, gender, no_time, cal_label)
            _ai_text = (
                "너는 내 사주를 객관적으로 분석하는 사주 명리 전문가야.\n"
                "아래 [내 사주 기본 정보]를 기준으로, 앞으로 내가 묻는 질문에 사주에 근거해 "
                "솔직하고 객관적으로 답해줘. 듣기 좋게 포장하지 말고, 유리한 점과 불리한 점(주의할 점)을 "
                "있는 그대로 알려줘.\n"
                "【중요】 사주를 전혀 모르는 사람도 이해하게, 전문용어(정재·편관·신약·오행 상생상극 같은 말)를 "
                "그대로 나열하지 말고 반드시 쉬운 일상 언어로 풀어서 설명해줘. 결론과 실생활 조언 위주로, 예를 들어가며.\n"
                "내 질문에 답할 때는 짧게 끝내지 말고, 근거와 예시를 충분히 들어 자세하고 길게 설명해줘. "
                "단, 어디까지나 쉬운 일상 언어로.\n"
                "사주팔자는 만세력마다 조금씩 다를 수 있으니, 아래 적힌 팔자를 그대로 기준으로 삼아 해석하면 돼.\n"
                "맨 처음엔 장문으로 풀지 말고 정보를 잘 받았다는 인사만 짧게 한 뒤, "
                "내가 궁금한 걸 물어볼 때까지 기다려줘.\n\n"
                "[내 사주 기본 정보]\n"
                + _basic
            )
            st.code(_ai_text, language=None)

    # ── 나: 타고난 성향 ──────────────────────────────────────────
    with t_me:
        m_char, m_money, m_love, m_job, m_health, m_fam, m_luck = st.tabs(
            ["성격", "재물", "연애", "직업", "건강", "가족·인연", "개운법"])
        with m_char:
            _narr_sec(_secs, '성격', '운성')
            with st.expander("일주론 — 타고난 특성 자세히", expanded=False):
                _render_ilju_card(name, pillars, no_time=no_time)
        with m_money:
            _narr_sec(_secs, '재물')
        with m_love:
            _narr_sec(_secs, '연애')
            with st.expander("잘 맞는 이성 타입", expanded=False):
                _narr(analyze_romantic_type(name, pillars, judge_strength(pillars), gender))
            with st.expander("배우자 자리 — 배우자 성향 · 인연", expanded=False):
                _render_baewuja_section(pillars, gender, rel_status=rel_status)
        with m_job:
            st.markdown('<div class="sec-header">직업 적성</div>', unsafe_allow_html=True)
            _jb_gyeok, _jb_yong, _jb_desc, _jb_jobs, _jb_yjobs = get_job_aptitude(pillars)
            st.markdown(
                f'<div style="background:#f5f3ff;border:1px solid #ddd4f8;border-radius:10px;'
                f'padding:10px 14px;margin-bottom:10px;">'
                f'<span style="font-size:0.85rem;font-weight:700;color:#6d28d9;">'
                f'{_jb_gyeok} — {_jb_desc}</span></div>',
                unsafe_allow_html=True
            )
            st.markdown('**격국에 맞는 직업군**')
            _jb_chips = '<div style="display:flex;flex-wrap:wrap;gap:7px;margin:6px 0 12px;">'
            for _jj in _jb_jobs:
                _jb_chips += (
                    f'<span style="background:#ede9fe;border:1px solid #c4b5fd;color:#4c1d95;'
                    f'padding:5px 13px;border-radius:20px;font-size:0.82rem;font-weight:600;">'
                    f'{_jj}</span>'
                )
            _jb_chips += '</div>'
            st.markdown(_jb_chips, unsafe_allow_html=True)
            if _jb_yjobs:
                st.markdown(f'**용신({_jb_yong}) 오행 보조 분야**')
                _yb_chips = '<div style="display:flex;flex-wrap:wrap;gap:7px;margin:6px 0 10px;">'
                for _yj in _jb_yjobs:
                    _yb_chips += (
                        f'<span style="background:#f0fdf4;border:1px solid #86efac;color:#166534;'
                        f'padding:5px 13px;border-radius:20px;font-size:0.82rem;font-weight:600;">'
                        f'{_yj}</span>'
                    )
                _yb_chips += '</div>'
                st.markdown(_yb_chips, unsafe_allow_html=True)
            _jb_gyeok_cat = _GYEOK_CAT_MAP.get(_jb_gyeok)
            _jb_gyeok_cmt = _GYEOK_YONG_JOB_COMMENT.get((_jb_gyeok_cat, _jb_yong), '') if _jb_gyeok_cat else ''
            if _jb_gyeok_cmt:
                st.markdown(
                    f'<div style="background:#fff;'
                    f'border:1px solid #e3dcf5;border-radius:10px;padding:11px 14px;margin-bottom:8px;">'
                    f'<div style="font-size:0.72rem;color:#9ca3af;font-weight:600;margin-bottom:4px;">{name}님 맞춤 직업 코멘트</div>'
                    f'<div style="font-size:0.82rem;color:#2d2250;line-height:1.65;">{_jb_gyeok_cmt}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
            st.caption('격국·용신 기반 통계적 경향으로, 실제 적성은 개인 경험·환경과 함께 판단하세요.')
            st.markdown('<div class="sec-header">직업운 풀이</div>', unsafe_allow_html=True)
            _narr_sec(_secs, '직업')
        with m_health:
            _narr_sec(_secs, '건강')
        with m_fam:
            st.markdown('<div class="sec-header">궁성 — 가족 · 직장 · 배우자 · 자녀 자리</div>', unsafe_allow_html=True)
            st.caption("년주·월주·일주·시주에 자리한 십성으로 조상, 직장, 배우자, 자녀와의 인연을 살펴봐요.")
            try:
                _pal_result = get_palace_analysis(name, pillars)
                if isinstance(_pal_result, list):
                    # get_palace_analysis는 ['- **년주** (…) [십성]', '  설명', …] 형태의 줄 목록을 반환
                    for _ti, _ds in zip(_pal_result[0::2], _pal_result[1::2]):
                        _ti = _ti.lstrip('- ').replace('**', '')
                        st.markdown(f'<div class="card"><div style="font-size:0.95rem;font-weight:700;color:#374151;margin-bottom:6px;">{_ti}</div><div style="font-size:0.92rem;color:#4b5563;line-height:1.7;">{_ds.strip()}</div></div>', unsafe_allow_html=True)
                elif isinstance(_pal_result, str):
                    st.markdown(_pal_result)
            except Exception as _e:
                st.warning(f"분석 중 오류: {_e}")
            st.markdown('<div class="sec-header">명궁 — 타고난 삶의 방향</div>', unsafe_allow_html=True)
            st.caption("명궁은 월지와 시지로 구하는 인생의 방향성이에요. 타고난 기질과 삶의 패턴을 보여줘요.")
            try:
                if len(pillars) < 4:
                    raise InputError("명궁은 태어난 시간을 알아야 볼 수 있어요.")
                _mg_result = get_mingung(pillars)
                if isinstance(_mg_result, tuple) and len(_mg_result) >= 2:
                    _mg_title, _mg_desc = _mg_result[0], _mg_result[1]
                else:
                    _mg_title, _mg_desc = str(_mg_result), ""
                st.markdown(f'<div class="card"><div style="font-size:0.95rem;font-weight:700;color:#6d28d9;margin-bottom:8px;">{_mg_title}</div><div style="font-size:0.85rem;color:#374151;line-height:1.8;">{_mg_desc}</div></div>', unsafe_allow_html=True)
            except InputError as _e:
                st.caption(str(_e))
            except Exception as _e:
                st.warning(f"분석 중 오류: {_e}")
        with m_luck:
            _narr_sec(_secs, '용신', '개운')
            with st.expander("오행 보충 — 색 · 방향 · 음식 · 활동", expanded=False):
                _supp_ilgan    = pillars[2][0]
                _supp_yong_idx = get_gyeokguk(pillars)[1]
                _supp_yong_nm  = OHAENG_NAMES[_supp_yong_idx]
                _supp_hee_idx  = (_supp_yong_idx + 4) % 5
                _supp_hee_nm   = OHAENG_NAMES[_supp_hee_idx]
                _supp_str_data = analyze_ohaeng_strength(pillars)
                _supp_low_nm   = min(_supp_str_data, key=_supp_str_data.get)
                _OHAENG_OH_LABEL = {0:'목',1:'화',2:'토',3:'금',4:'수'}
                _supp_targets  = list(dict.fromkeys([_supp_yong_nm, _supp_hee_nm, _supp_low_nm]))
                _ilg_yong_cmt  = _ILGAN_YONGSHIN_COMMENT.get((_supp_ilgan, _supp_yong_nm), '')
                _is_gang       = _str8 in {'극왕(極旺)', '태강(太强)', '신강(身强)', '중화신강'}
                _str_yong_cmt  = _STRENGTH_YONG_COMMENT.get((_is_gang, _supp_yong_nm), '')
                st.markdown(
                    f'<div style="font-size:0.78rem;color:#6b7280;margin-bottom:10px;">'
                    f'용신 <b style="color:#7c3aed;">{_supp_yong_nm}({_supp_yong_idx+1})</b>·'
                    f'희신 <b style="color:#2563eb;">{_supp_hee_nm}</b>·'
                    f'최약 <b style="color:#dc2626;">{_supp_low_nm}</b> 기운을 보충하세요.</div>',
                    unsafe_allow_html=True,
                )
                if _ilg_yong_cmt or _str_yong_cmt:
                    _inner = ''
                    if _ilg_yong_cmt:
                        _inner += (
                            f'<div style="font-size:0.72rem;color:#9ca3af;font-weight:600;margin-bottom:4px;">{name}님 맞춤 코멘트</div>'
                            f'<div style="font-size:0.82rem;color:#4c1d95;line-height:1.65;">{_ilg_yong_cmt}</div>'
                        )
                    if _str_yong_cmt:
                        _sep = '<div style="border-top:1px solid #e9d5ff;margin:8px 0;"></div>' if _ilg_yong_cmt else ''
                        _str_label = '신강' if _is_gang else '신약'
                        _inner += (
                            f'{_sep}'
                            f'<div style="font-size:0.72rem;color:#9ca3af;font-weight:600;margin-bottom:4px;">{_str_label} 활동 조언</div>'
                            f'<div style="font-size:0.82rem;color:#4c1d95;line-height:1.65;">{_str_yong_cmt}</div>'
                        )
                    st.markdown(
                        f'<div style="background:linear-gradient(135deg,#fdf4ff,#f5f3ff);'
                        f'border:1px solid #e9d5ff;border-radius:10px;padding:11px 14px;margin-bottom:12px;">'
                        f'{_inner}</div>',
                        unsafe_allow_html=True,
                    )
                for _s_nm in _supp_targets:
                    _s = _OH_SUPPLEMENT.get(_s_nm)
                    if not _s: continue
                    _is_yong = (_s_nm == _supp_yong_nm)
                    _s_bg  = 'linear-gradient(135deg,#f5f3ff,#ede9fe)' if _is_yong else '#f9fafb'
                    _s_bd  = '#c4b5fd' if _is_yong else '#e5e7eb'
                    _s_tc  = '#6d28d9' if _is_yong else '#374151'
                    _s_tag = '<span style="font-size:0.72rem;background:#ede9fe;color:#7c3aed;border-radius:3px;padding:1px 6px;margin-left:5px;font-weight:700;">용신</span>' if _is_yong else ''
                    _col_chips = ''.join(
                        f'<span style="display:inline-flex;align-items:center;gap:3px;background:#f9fafb;border:1px solid #e5e7eb;'
                        f'padding:3px 9px;border-radius:12px;font-size:0.75rem;margin-right:4px;">'
                        f'<span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:{hx};"></span>{nm}'
                        f'</span>'
                        for hx, nm in _s['colors']
                    )
                    st.markdown(
                        f'<div style="background:{_s_bg};border:1px solid {_s_bd};border-radius:12px;'
                        f'padding:13px 16px;margin-bottom:10px;">'
                        f'<div style="font-size:0.9rem;font-weight:800;color:{_s_tc};margin-bottom:8px;">'
                        f'{_s_nm}({["木","火","土","金","水"][["목","화","토","금","수"].index(_s_nm)]}) 기운 보충{_s_tag}</div>'
                        f'<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:6px;margin-bottom:8px;">'
                        f'<div style="background:rgba(255,255,255,0.7);border-radius:8px;padding:7px 10px;">'
                        f'<div style="font-size:0.72rem;color:#9ca3af;font-weight:600;margin-bottom:3px;">방향</div>'
                        f'<div style="font-size:0.8rem;font-weight:700;color:#374151;">{_s["direction"]}</div>'
                        f'</div>'
                        f'<div style="background:rgba(255,255,255,0.7);border-radius:8px;padding:7px 10px;">'
                        f'<div style="font-size:0.72rem;color:#9ca3af;font-weight:600;margin-bottom:3px;">행운 숫자</div>'
                        f'<div style="font-size:0.8rem;font-weight:700;color:#374151;">{_s["number"]}</div>'
                        f'</div>'
                        f'<div style="background:rgba(255,255,255,0.7);border-radius:8px;padding:7px 10px;">'
                        f'<div style="font-size:0.72rem;color:#9ca3af;font-weight:600;margin-bottom:3px;">음미</div>'
                        f'<div style="font-size:0.8rem;font-weight:700;color:#374151;">{_s["taste"]}</div>'
                        f'</div>'
                        f'</div>'
                        f'<div style="margin-bottom:6px;">'
                        f'<div style="font-size:0.72rem;color:#9ca3af;font-weight:600;margin-bottom:4px;">추천 색상</div>'
                        f'{_col_chips}</div>'
                        f'<div style="margin-bottom:6px;">'
                        f'<div style="font-size:0.72rem;color:#9ca3af;font-weight:600;margin-bottom:3px;">도움되는 음식</div>'
                        f'<div style="font-size:0.78rem;color:#374151;">{", ".join(_s["foods"])}</div>'
                        f'</div>'
                        f'<div style="margin-bottom:6px;">'
                        f'<div style="font-size:0.72rem;color:#9ca3af;font-weight:600;margin-bottom:3px;">추천 활동</div>'
                        f'<div style="font-size:0.78rem;color:#374151;">{", ".join(_s["activities"])}</div>'
                        f'</div>'
                        f'<div style="background:rgba(255,255,255,0.5);border-radius:6px;padding:6px 10px;'
                        f'font-size:0.75rem;color:#6b7280;">{_s["tip"]}</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

    # ── 운세: 올해 · 월별 · 대운 · 세운 ──────────────────────────
    with t_luck:
        _now_d = datetime.now(_KST)
        _ny = _now_d.year + 1 if _now_d.month >= 11 else _now_d.year
        _ny_lbl = f"{_ny} 신년운세"
        if _now_d.month >= 11:
            f_new, f_year, f_month, f_dae, f_se = st.tabs([_ny_lbl, "올해", "월별", "대운", "세운"])
        else:
            f_year, f_month, f_dae, f_se, f_new = st.tabs(["올해", "월별", "대운", "세운", _ny_lbl])
        with f_new:
            try:
                _narr(analyze_newyear_summary(name, pillars, year, _ny, daeun=daeun, rel_status=rel_status))
                with st.expander("전체 풀이 보기", expanded=False):
                    st.markdown(_md(analyze_this_year(name, pillars, year, _ny, rel_status)))
            except Exception as _e:
                st.warning(f"신년운세 계산 중 오류: {_e}")
        with f_year:
            _render_thisyear_section(name, pillars, year, card_id=card_id, rel_status=rel_status, daeun=daeun)
        with f_month:
            st.caption("월운은 매달 바뀌는 운이에요. 그해 흐름 안에서 좋은 달과 조심할 달을 확인할 수 있어요.")
            _render_wolun_section(pillars, year, name=name, card_id=card_id, rel_status=rel_status, gender=gender, no_time=no_time)
            with st.expander("올해 12개월 흐름 (십성 기준)", expanded=False):
                try:
                    _cur_yr2 = datetime.now(_KST).year
                    _mf_text = analyze_month_fortune(name, pillars, _cur_yr2)
                    if _mf_text:
                        _narr(_mf_text)
                except Exception as _e:
                    st.warning(f"분석 중 오류: {_e}")
        with f_dae:
            st.caption("대운은 약 10년 단위로 바뀌는 큰 흐름이에요. 지금 어떤 대운에 있느냐에 따라 삶의 방향과 기회가 달라져요.")
            _render_daewoon_table(start_age, forward, daeun)
            _narr(analyze_daewoon_narrative(name, pillars, daeun, start_age, forward))
        with f_se:
            st.caption("세운은 매년 바뀌는 그해의 운이에요. 대운의 큰 흐름 안에서 해마다 오는 변화를 보여줘요.")
            _render_sewoon_section(name, pillars, year, daeun, card_id=card_id, gender=gender, no_time=no_time)
            try:
                _cur_yr = datetime.now(_KST).year
                _sw_detail = analyze_sewoon_detail(name, pillars, _cur_yr, daeun, year)
                if _sw_detail:
                    with st.expander(f"{_cur_yr}년 세운 상세 분석", expanded=False):
                        _narr(_sw_detail)
            except Exception:
                pass

    # ── 전문가용: 판단 근거 · 명식 세부 ──────────────────────────
    with t_pro:
        st.caption("풀이의 판단 근거와 명식 세부예요. 명리 용어가 그대로 나와요.")
        with st.expander("용신 · 기신 판단 근거", expanded=False):
            st.markdown(explain_yongshin(pillars))
            st.markdown('<div class="sec-header">상신(相神) — 용신을 돕는 오행</div>', unsafe_allow_html=True)
            st.caption("상신은 용신이 제 역할을 하도록 옆에서 받쳐주는 보조 오행이에요.")
            _sang_list, _sang_gyeok = get_sangshin(pillars)
            _yong_nm = OHAENG_NAMES[get_gyeokguk(pillars)[1]]
            st.caption(f"格局: {_sang_gyeok}  |  용신: {_yong_nm}")
            if not _sang_list:
                st.caption("상신 후보가 없어요.")
            for _s in _sang_list:
                _s_bg    = "#f5f3ff" if _s["exist"] else "#f9fafb"
                _s_bd    = "#ddd4f8" if _s["exist"] else "#e5e7eb"
                _s_col   = "#5b21b6" if _s["exist"] else "#6b7280"
                _s_icon  = "" if _s["exist"] else ""
                _tuchul  = " · 천간 투출 " if _s["tuchul"] else ""
                _role_desc = (
                    f"용신({_yong_nm})을 생(生)해 힘을 보탬"
                    if _s["role"] == "생조"
                    else "기신을 극(剋)해 용신을 보호"
                )
                _exist_desc = (
                    f"사주에 {_s['cnt']}개 존재"
                    if _s["exist"]
                    else "사주에 없음 — 대운·세운에서 들어올 때 활성화"
                )
                st.markdown(
                    f'<div style="background:{_s_bg};border:1px solid {_s_bd};border-radius:10px;'
                    f'padding:10px 14px;margin-bottom:8px;">'
                    f'<div style="font-size:0.88rem;font-weight:700;color:{_s_col};">'
                    f'{_s["nm"]} — {_s["role"]} ({_role_desc}){_tuchul}</div>'
                    f'<div style="font-size:0.8rem;color:#374151;margin-top:4px;">{_exist_desc}</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )

        with st.expander("득령 · 통관 · 조후", expanded=False):
            try:
                _dr_got, _dr_score, _dr_season = get_deukryeong(pillars)
                _dr_label = "득령 — 계절 기운을 얻음" if _dr_got else "실령 — 계절 기운을 얻지 못함"
                st.markdown(
                    f'<div class="card"><div class="card-lbl">득령(得令) — 일간이 태어난 계절의 기운을 얻었는지</div>'
                    f'<b>{_dr_label}</b> · {_dr_season} 출생 (강도 {_dr_score})</div>',
                    unsafe_allow_html=True)
                _gyeok3 = get_gyeokguk(pillars)
                _tg_oh, _tg_nm = get_tonggwan(pillars, _gyeok3[1], _gyeok3[2])
                _tg_body = (f'<b>{_tg_nm}</b> — 이 기운을 보충하면 사주의 균형이 잡혀요.' if _tg_nm
                            else '통관 오행이 필요한 구조가 아니에요.')
                st.markdown(
                    f'<div class="card"><div class="card-lbl">통관(通關) — 상극하는 두 오행 사이를 이어주는 오행</div>'
                    f'{_tg_body}</div>',
                    unsafe_allow_html=True)
            except Exception as _e:
                st.warning(f"분석 중 오류: {_e}")
            _jh_season, _jh_em, _jh_ohs, _jh_desc = get_johu_desc(pillars)
            _jh_oa = analyze_ohaeng(pillars, apply_gan_hwa=True)
            st.markdown(
                f'<div class="card"><div class="card-lbl">조후(調候) — 계절의 온도 균형 · {_jh_season} 출생</div>'
                f'{_jh_desc}</div>',
                unsafe_allow_html=True)
            _jh_basis = get_yongshin(pillars)[2]
            if _jh_basis == '조후(調候)':
                st.caption("이 사주는 온도가 크게 치우쳐 있어서 조후 오행이 그대로 용신이 됐어요.")
            elif '+조후' in _jh_basis:
                st.caption("억부(강약)로 정한 용신 후보 가운데 조후에도 맞는 오행을 용신으로 골랐어요.")
            else:
                st.caption("온도가 극단적인 사주가 아니라서 조후는 보조 참고로만 봐요. 용신은 억부(강약) 기준이에요.")
            if _jh_ohs:
                _jh_chips = ''
                for _jo in _jh_ohs:
                    _jnm = OHAENG_NAMES[_jo]
                    _jcnt = _jh_oa.get(_jnm, 0)
                    _jcls = 'good' if _jcnt >= 1 else 'warn'
                    _jh_chips += f'<span class="chip {_jcls}">{_jnm} {_jcnt}개</span>'
                st.markdown(
                    f'<div class="card-lbl">조후에 필요한 오행 (초록 = 사주에 있음 · 빨강 = 없음)</div>'
                    f'<div class="chips">{_jh_chips}</div>',
                    unsafe_allow_html=True)

        with st.expander("오행 분포", expanded=False):
            _str_data  = analyze_ohaeng_strength(pillars)
            _cnt_data  = analyze_ohaeng(pillars, apply_gan_hwa=True)
            _OH_BAR_CLR = {'목':'#4ade80','화':'#f87171','토':'#fbbf24','금':'#94a3b8','수':'#60a5fa'}
            _OH_TXT_CLR = {'목':'#166534','화':'#991b1b','토':'#92400e','금':'#1e3a5f','수':'#1e40af'}
            _yong_nm_chart = OHAENG_NAMES[get_gyeokguk(pillars)[1]]
            _bar_html = '<div style="padding:4px 0;">'
            for _oh_nm in ['목','화','토','금','수']:
                _pct  = _str_data.get(_oh_nm, 0)
                _cnt  = _cnt_data.get(_oh_nm, 0)
                _clr  = _OH_BAR_CLR[_oh_nm]
                _tc   = _OH_TXT_CLR[_oh_nm]
                _is_yong = (_oh_nm == _yong_nm_chart)
                _bg   = 'rgba(255,255,255,0.6)' if not _is_yong else '#f5f3ff'
                _bd   = '1px solid #e5e7eb' if not _is_yong else '1px solid #c4b5fd'
                _yong_tag = ' <span style="font-size:0.75rem;background:#ede9fe;color:#6d28d9;border-radius:3px;padding:1px 4px;">용신</span>' if _is_yong else ''
                _bar_html += (
                    f'<div style="display:flex;align-items:center;margin-bottom:7px;'
                    f'background:{_bg};border:{_bd};border-radius:8px;padding:5px 10px;">'
                    f'<div style="width:24px;font-size:0.82rem;font-weight:700;color:{_tc};">{_oh_nm}</div>'
                    f'<div style="flex:1;background:#e5e7eb;border-radius:4px;height:16px;margin:0 10px;overflow:hidden;">'
                    f'<div style="width:{min(_pct,100):.1f}%;background:{_clr};height:100%;border-radius:4px;"></div></div>'
                    f'<div style="width:110px;text-align:right;font-size:0.75rem;color:#374151;">'
                    f'{_pct:.1f}% ({_cnt}개){_yong_tag}</div>'
                    f'</div>'
                )
            _bar_html += '</div>'
            st.markdown(_bar_html, unsafe_allow_html=True)
            st.caption('계절·지장간 가중치가 반영된 오행 강도 비율입니다.')

        with st.expander("명식 세부 — 지장간 · 공망 · 형 · 합충", expanded=False):
            st.markdown('<div class="sec-header">지장간(支藏干) — 지지 속 숨은 천간</div>', unsafe_allow_html=True)
            ilgan_in = pillars[2][0]
            _HDR_NAMES = ['년주','월주','일주','시주']
            _PILLAR_ROLES = ['조상·뿌리','부모·형제·직업','나·배우자','자녀·말년']
            _JEONGI_LABEL = {3:'정기(正氣)', 2:'중기(中氣)', 1:'여기(餘氣)'}
            st.markdown(
                '<div style="font-size:0.82rem;color:#555;margin-bottom:10px;">'
                '지지 안에 숨어있는 천간(지장간)은 표면에 보이지 않지만 실제로 작용하는 에너지예요.<br>'
                '<b>정기(正氣)</b>가 가장 강하게 작용하고, 중기·여기 순으로 영향력이 약해져요.</div>',
                unsafe_allow_html=True
            )
            order_idx = [2,1,0] if no_time else [3,2,1,0]
            hdr_list  = ['일주','월주','년주'] if no_time else ['시주','일주','월주','년주']
            for col_i, (pi, hdr) in enumerate(zip(order_idx, hdr_list)):
                g_i, j_i = pillars[pi]
                jjgs = JIJANGAN[j_i]  # 지장간 한자 리스트 (여기→정기 순)
                st.markdown(f'**{hdr} ({CHEONGAN[g_i]}{JIJI[j_i]})**')
                _rows = []
                for k, jg_char in enumerate(jjgs):
                    # 지장간 인덱스 (한자→인덱스)
                    jg_idx = next((gi for gi, c in enumerate(CHEONGAN) if c == jg_char), None)
                    if jg_idx is None:
                        continue
                    ss = '일간' if (jg_idx == ilgan_in) else get_sipseong(ilgan_in, OHAENG_IDX[jg_idx], jg_idx % 2)
                    strength_label = _JEONGI_LABEL.get(len(jjgs) - k, '여기(餘氣)')
                    _rows.append(f'{strength_label}: **{jg_char}** ({OHAENG_NAMES[OHAENG_IDX[jg_idx]]} · {ss})')
                for row in _rows:
                    st.markdown(f'- {row}')
                if pi == 1:  # 월지
                    st.caption('월지 정기가 格局의 핵심이에요.')
                st.markdown('---')
            if _gm_hits:
                st.markdown('<div class="sec-header">공망(空亡)</div>', unsafe_allow_html=True)
                st.caption("공망은 해당 기둥의 기운이 비어 있는 상태예요. 어느 자리에 있느냐에 따라 그 분야가 약해질 수 있어요.")
                _GM_PILLAR = {0:'년주', 1:'월주', 2:'일주', 3:'시주'}
                _GM_DESC = {
                    0: ('뿌리·조상이 약해요', '고향·조상 덕이 적고, 어릴 때 환경이 불안정했을 수 있어요. 대신 자수성가 에너지가 강해져요.'),
                    1: ('형제·직장이 흔들려요', '형제 인연이 얇거나 직업의 변동이 많아요. 일에서 실속보다 경험이 먼저 쌓이는 구조예요.'),
                    2: ('배우자·건강 주의', '배우자 인연이 늦거나 관계에 공허함이 생기기 쉬워요. 건강은 겉으로 드러나지 않는 부분을 챙기세요.'),
                    3: ('자녀·말년이 고독할 수 있어요', '자녀 인연이 적거나 말년에 혼자인 시간이 많아요. 스스로 내면을 채우는 취미나 신앙이 중요해요.'),
                }
                for _gi, _gj in _gm_hits:
                    _gm_short, _gm_long = _GM_DESC.get(_gi, ('해당 기둥 공망', ''))
                    st.markdown(
                        f'<div style="background:#fff1f2;border:1px solid #fca5a5;border-radius:12px;padding:14px 16px;margin-bottom:10px;">'
                        f'<div style="font-size:0.9rem;font-weight:700;color:#be123c;margin-bottom:4px;">'
                        f'{_GM_PILLAR[_gi]} {JIJI[_gj]} 공망 — {_gm_short}</div>'
                        f'<div style="font-size:0.83rem;color:#374151;line-height:1.6;">{_gm_long}</div></div>',
                        unsafe_allow_html=True
                    )
            if _hy_list:
                st.markdown('<div class="sec-header">지지형(地支刑)</div>', unsafe_allow_html=True)
                st.caption("형은 지지끼리 부딪히는 관계예요. 해당 분야에서 긴장·마찰이 생길 수 있어요.")
                for _hy_nm, _hy_kind, _hy_desc in _hy_list:
                    st.markdown(
                        f'<div style="background:#fef2f2;border:1px solid #fca5a5;border-radius:12px;'
                        f'padding:14px 16px;margin-bottom:10px;">'
                        f'<div style="font-size:0.9rem;font-weight:700;color:#b91c1c;margin-bottom:4px;">'
                        f'{_hy_nm} — {_hy_kind}</div>'
                        f'<div style="font-size:0.83rem;color:#374151;line-height:1.6;">{_hy_desc}</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
            if _secs.get('관계'):
                st.markdown('<div class="sec-header">합 · 충 관계</div>', unsafe_allow_html=True)
                _narr(_secs['관계'])

        with st.expander("신살 — 귀인 · 흉살", expanded=False):
            st.caption("신살은 사주에 나타나는 특별한 별이에요. 귀인성은 돕는 별, 흉살은 조심할 별이에요.")
            _render_sal_detail(pillars)


# ── Gemini 고민상담 헬퍼 ──────────────────────────────────────────────────

def _build_saju_ctx(r: dict, sel_year: int) -> str:
    """사주 정보를 Gemini 프롬프트용 텍스트로 변환"""
    pillars = r['pillars']
    ilgan   = pillars[2][0]
    strength = judge_strength(pillars)
    gyeok_name, _, ki_list = get_gyeokguk(pillars)
    ya_oh, ya_name, _, _, _ = get_yongshin(pillars)
    ki_names = [OHAENG_NAMES[k] for k in ki_list]
    yg, yj = _year_pillar(sel_year)
    ss_g = get_sipseong(ilgan, OHAENG_IDX[yg], yg % 2)
    return (
        f"- 이름: {r['name']}\n"
        f"- 일간: {CHEONGAN[ilgan]}({OHAENG_NAMES[OHAENG_IDX[ilgan]]})\n"
        f"- 格局: {gyeok_name}\n"
        f"- 신강/신약: {strength}\n"
        f"- 용신: {ya_name}\n"
        f"- 기신: {', '.join(ki_names) if ki_names else '없음'}\n"
        f"- {sel_year}년 세운: {CHEONGAN[yg]}{JIJI[yj]}년 ({ss_g}운)\n"
        f"- 연애 상태: {r.get('rel_status', '솔로')}"
    )


def _secret_gemini_key() -> str:
    """st.secrets에서 Gemini 키 — 최상위 또는 [firebase] 섹션 아래에 들어간 경우 모두 허용"""
    for _path in (("GEMINI_API_KEY",), ("firebase", "GEMINI_API_KEY")):
        try:
            _v = st.secrets
            for _k in _path:
                _v = _v[_k]
            if _v:
                return str(_v)
        except Exception:
            pass
    return ""


def _ask_gemini(question: str, saju_ctx: str, history=None) -> str:
    """Gemini 사주 기반 고민 답변 요청 — history 있으면 멀티턴 대화 유지"""
    try:
        from google import genai as _genai
    except ImportError:
        return "⚠️ google-genai 패키지가 설치되지 않았어요. `pip install google-genai` 실행 후 재시작하세요."
    api_key = _secret_gemini_key()
    if not api_key:
        import os, re as _re
        _sp = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.streamlit', 'secrets.toml')
        try:
            with open(_sp, 'r', encoding='utf-8') as _f:
                _m = _re.search(r'^GEMINI_API_KEY\s*=\s*"([^"]+)"', _f.read(), _re.MULTILINE)
            if _m:
                api_key = _m.group(1)
        except Exception:
            pass
    if not api_key:
        api_key = st.session_state.get("_gemini_api_key", "")
    if not api_key:
        return "⚠️ Gemini API 키를 사이드바에 입력해주세요."
    try:
        client = _genai.Client(api_key=api_key)
        _sys = (
            "당신은 사주팔자 전문 상담사입니다. "
            "아래 사주 정보를 바탕으로 사용자의 고민에 실용적인 조언을 해주세요. "
            "이전 대화가 있으면 맥락을 이어서 답변하세요.\n\n"
            f"[사주 정보]\n{saju_ctx}\n\n"
            "답변 조건:\n"
            "- 사주 정보(일간, 格局, 용신/기신, 올해 세운)를 구체적으로 언급\n"
            "- 올해 운세 흐름과 연결해서 답변\n"
            "- 실용적이고 구체적인 행동 조언 포함\n"
            "- '언제 만나나요', '몇 월에', '몇 년도에' 등 시기를 묻는 질문에는 반드시 구체적인 시기를 답할 것. "
            "  용신 오행이 강한 월지(예: 금 용신이면 申월·酉월, 수 용신이면 亥월·子월)나 "
            "  세운·월운 흐름을 근거로 '○월 무렵', '하반기 ○~○월' 처럼 명확하게 제시. 모호하게 회피 금지.\n"
            "- 한국어로 자연스럽게, 400자 내외"
        )
        # 멀티턴: history[0]에 시스템 컨텍스트를 붙여 첫 메시지로, 이후 교대 구조 유지
        if history and len(history) > 1:
            _contents = [{"role": "user", "parts": [{"text": _sys + "\n\n" + history[0]["content"]}]}]
            for _m in history[1:]:
                _role = "user" if _m["role"] == "user" else "model"
                _contents.append({"role": _role, "parts": [{"text": _m["content"]}]})
        else:
            _contents = _sys + f"\n\n[고민]\n{question}"
        import time as _time
        # 2.0 계열은 종료됨(404) — 앞 모델이 503/429/404면 다음 모델로 넘어감
        _models = ["gemini-3.5-flash", "gemini-flash-latest", "gemini-2.5-flash", "gemini-3.5-flash-lite"]
        _last_err = None
        for _mdl in _models:
            for _try in range(2):
                try:
                    resp = client.models.generate_content(model=_mdl, contents=_contents)
                    if resp.text:
                        return resp.text
                    _last_err = "빈 응답"
                    break
                except Exception as _e:
                    _last_err = _e
                    if ("503" in str(_e) or "UNAVAILABLE" in str(_e)) and _try == 0:
                        _time.sleep(2)
                        continue
                    break
        return f"⚠️ 잠시 후 다시 시도해주세요. ({_last_err})"
    except Exception as e:
        return f"⚠️ API 오류: {e}"


_DAEUN_SEWOON_CROSS = {
    # ══ 비견대운 ══
    ('비견', '비견'): '독립·자아 에너지가 대운과 세운 양쪽에서 겹쳐요. 고집이 극대화되어 주변과 마찰이 잦아지기 쉬우니, 내가 옳아도 한 발 물러서는 연습이 이 해의 핵심이에요.',
    ('비견', '겁재'): '경쟁과 손실 위험이 강하게 올라오는 해예요. 동업·보증·공동투자는 절대 피하고, 재물 거래는 반드시 서면으로만 처리하세요.',
    ('비견', '식신'): '독립 에너지가 창의 성과로 자연스럽게 흘러가는 이상적인 조합이에요. 혼자 힘으로 만들어낸 결과물이 인정받는 해예요.',
    ('비견', '상관'): '자기 표현 욕구가 폭발하는 해예요. 창의 에너지를 생산적으로 쏟으면 성과가 나오지만, 말이 앞서 구설이 생기지 않도록 주의하세요.',
    ('비견', '편재'): '자수성가 기회가 찾아오는 해예요. 혼자 벌고 혼자 운용하는 구조가 가장 잘 맞고, 동업 제안은 아무리 좋아 보여도 이 해엔 보류하세요.',
    ('비견', '정재'): '독립 기반 위에 안정 수입이 더해지는 흐름이에요. 꾸준히 쌓아온 실력이 현실적인 수입으로 이어지는 해예요.',
    ('비견', '편관'): '압박과 경쟁이 동시에 몰아치는 체력·심리 소모가 최고조인 해예요. 싸울 싸움과 피할 싸움을 냉정하게 구분하는 것이 이 해를 버티는 전략이에요.',
    ('비견', '정관'): '독립심과 조직 원칙이 충돌하기 쉬운 해예요. 내 방식을 고집하기보다 공식 룰 안에서 움직이면 오히려 인정받는 기회가 생겨요.',
    ('비견', '편인'): '혼자 파고드는 에너지가 강해져 고립이 깊어질 수 있어요. 전문성은 쌓이지만 주변과의 소통을 의식적으로 늘리지 않으면 기회를 놓쳐요.',
    ('비견', '정인'): '귀인이나 멘토가 독립 의지를 뒷받침해주는 흐름이에요. 배움과 지원이 자립의 발판이 되는 해예요.',
    # ══ 겁재대운 ══
    ('겁재', '비견'): '경쟁과 자아 과잉이 동시에 강해지는 해예요. 충동적인 독립 시도나 맞불 경쟁은 손실로 이어지기 쉬우니, 에너지를 하나의 목표에만 집중하세요.',
    ('겁재', '겁재'): '재물 손실과 경쟁 충돌 위험이 10년 중 가장 극대화되는 해예요. 투자·동업·보증은 완전히 차단하고, 지키는 것에만 집중해야 해요.',
    ('겁재', '식신'): '강한 충동 에너지가 창의적 출구를 만나는 해예요. 경쟁 대신 내 결과물을 만드는 데 쏟으면 생각보다 좋은 성과가 나와요.',
    ('겁재', '상관'): '날카로운 표현과 충동이 겹쳐 말실수·구설 위험이 가장 높은 해예요. 계약서 확인과 언행 관리가 이 해의 최우선 과제예요.',
    ('겁재', '편재'): '큰 재물 기회처럼 보이지만 위험도 함께 극대화되는 해예요. 욕심을 한 템포 줄이지 않으면 들어온 것보다 더 많이 나가요.',
    ('겁재', '정재'): '안정을 원하지만 경쟁 기운이 방해하는 해예요. 고정 수입을 지키는 것에 집중하고, 새로운 재물 시도는 내년으로 미루는 게 현명해요.',
    ('겁재', '편관'): '외부 압박과 내부 충동이 동시에 최고조인 해예요. 감정적으로 반응하면 모든 전선에서 불리해지니, 철저히 전략적으로 움직여야 해요.',
    ('겁재', '정관'): '충동과 규율이 충돌하는 해예요. 조직 안에서 규칙을 지키는 것이 답답해도, 이 해엔 공식 룰을 따르는 쪽이 훨씬 유리해요.',
    ('겁재', '편인'): '혼자 고집스럽게 파고드는 에너지가 강해져요. 직관은 날카로워지지만 주변 의견을 차단하면 중요한 정보를 놓칠 수 있어요.',
    ('겁재', '정인'): '귀인의 도움이 충동적 결정을 막아주는 해예요. 중요한 선택 전에 신뢰하는 멘토나 어른의 의견을 반드시 듣고 움직이세요.',
    # ══ 식신대운 ══
    ('식신', '비견'): '창의 에너지가 독립 의지와 만나는 해예요. 내가 직접 만든 것으로 자립하려는 욕구가 강해지고, 그 방향이 현실적으로 맞는 해예요.',
    ('식신', '겁재'): '창의 성과를 경쟁자가 가로채거나 재물이 새는 패턴이 생기기 쉬운 해예요. 저작권·계약서 관리를 철저히 하세요.',
    ('식신', '식신'): '창의·표현·여유 에너지가 두 배로 넘치는 해예요. 즐기면서 일한 것들이 성과로 이어지는 10년 중 가장 행복한 해예요.',
    ('식신', '상관'): '창의 에너지가 폭발적으로 분출되는 해예요. 혁신적 결과물이 나오지만 말이 앞서는 실수도 잦아지니, 표현의 방향만 조율하면 돼요.',
    ('식신', '편재'): '재능이 재물로 연결되는 흐름이 가장 강한 해예요. 콘텐츠·강의·기획 등 내 실력으로 버는 수익 구조를 이 해에 만들어두세요.',
    ('식신', '정재'): '꾸준한 창의 활동이 안정적 수입으로 정착되는 해예요. 무리한 확장 없이 지금 하는 것을 더 잘하는 방향이 가장 유리해요.',
    ('식신', '편관'): '여유로운 대운에 압박이 들어오는 해예요. 무리하지 않고 스스로 속도를 조율하는 사람이 이 해를 가장 잘 보내요.',
    ('식신', '정관'): '창의력이 공식 인정을 받는 해예요. 그동안 만들어온 결과물이 조직이나 기관에서 평가받는 기회가 찾아와요.',
    ('식신', '편인'): '창의·직관 에너지가 겹쳐 아이디어가 풍부해지는 해예요. 생각이 너무 많아 실행이 느려지지 않도록 하나씩 마무리하는 연습이 필요해요.',
    ('식신', '정인'): '귀인의 지원이 창의 활동에 날개를 달아주는 해예요. 배움에 투자하거나 좋은 스승을 만나면 이 해의 에너지가 극대화돼요.',
    # ══ 상관대운 ══
    ('상관', '비견'): '표현 욕구와 자아 고집이 겹쳐 인간관계 마찰이 가장 커지는 해예요. 내가 옳아도 방식을 부드럽게 조율하는 것이 관계와 성과를 동시에 지켜요.',
    ('상관', '겁재'): '말실수와 재물 손실이 동시에 터질 수 있는 해예요. 충동적 언행과 금전 결정을 하루 이상 두고 식힌 뒤 실행하는 습관이 필수예요.',
    ('상관', '식신'): '표현·창의 에너지가 두 배로 넘쳐 가장 생산적인 해예요. 만들고 표현하는 모든 것이 좋은 반응을 얻는 시기예요.',
    ('상관', '상관'): '혁신과 반골 기질이 극대화되는 해예요. 기존 틀을 깨는 시도가 빛을 발하지만, 권위와의 충돌도 최고조이니 싸울 자리를 골라야 해요.',
    ('상관', '편재'): '전문성과 언변이 직접 수익으로 연결되는 해예요. 강의·컨설팅·콘텐츠 수익이 활발해지고, 새 클라이언트를 확보하기 좋은 타이밍이에요.',
    ('상관', '정재'): '창의 에너지가 안정적 수입 구조로 자리잡는 해예요. 기존에 만들어온 콘텐츠나 기술이 꾸준한 수익원이 되는 흐름이에요.',
    ('상관', '편관'): '날카로운 표현과 외부 압박이 맞부딪히는 해예요. 정면 돌파보다 우회 전략이 훨씬 효과적이에요. 말보다 결과물로 증명하세요.',
    ('상관', '정관'): '자유로운 기질과 규율이 부딪히는 해예요. 조직 안에서 자기 방식을 고집하면 손해를 보니, 공식 틀 안에서 창의성을 발휘하는 균형이 필요해요.',
    ('상관', '편인'): '직관과 아이디어가 폭발적으로 쏟아지는 해예요. 생각을 기록하고 하나씩 실행으로 옮기지 않으면 아이디어가 공중에서 사라져요.',
    ('상관', '정인'): '귀인이 날카로운 언행을 중화시켜주는 해예요. 신뢰하는 사람의 조언이 충동적 결정을 막아주고, 좋은 방향으로 이끌어줘요.',
    # ══ 편재대운 ══
    ('편재', '비견'): '재물 확장의 10년에 경쟁자가 등장하는 해예요. 동업·공동투자 분쟁 위험이 높으니 재물 거래는 단독으로, 계약서로만 처리하세요.',
    ('편재', '겁재'): '큰 기회가 오는 동시에 손실 위험도 극대화되는 해예요. 욕심을 반으로 줄이고 분산 투자·소규모 시작 원칙을 반드시 지키세요.',
    ('편재', '식신'): '재물과 창의가 시너지를 내는 이상적인 해예요. 좋아하는 것으로 돈을 버는 구조가 현실이 되는 흐름이에요.',
    ('편재', '상관'): '언변과 활동력이 결합해 영업·협상·거래에서 두드러진 성과가 나오는 해예요. 다만 과잉 자신감에서 비롯된 무리한 약속은 피하세요.',
    ('편재', '편재'): '재물 운용 에너지가 10년 중 가장 강한 해예요. 기회가 크게 열리지만 과욕을 부리면 반대로 크게 잃는 해이기도 해요. 분산이 핵심이에요.',
    ('편재', '정재'): '활발한 재물 확장의 대운에 안정 수입이 더해지는 이상적인 조합이에요. 무리한 도전보다 기존 수익 구조를 다지면서 자산을 쌓는 해예요.',
    ('편재', '편관'): '도전과 기회가 동시에 압박으로 다가오는 해예요. 체력 관리를 최우선으로 하면서 선택과 집중 전략을 유지하면 성과가 나와요.',
    ('편재', '정관'): '사업·투자 기회가 공식 경로로 연결되는 해예요. 기관·조직과의 협업이나 공식 계약에서 좋은 결과가 나오는 흐름이에요.',
    ('편재', '편인'): '아이디어가 재물 기회로 연결되는 해예요. 직관으로 발견한 틈새 기회가 실제 수익이 될 수 있으니 빠르게 검증하고 움직이세요.',
    ('편재', '정인'): '귀인이나 전문가의 조언이 재물 결정을 도와주는 해예요. 큰 거래나 투자 전에 신뢰할 수 있는 전문가 의견을 반드시 구하세요.',
    # ══ 정재대운 ══
    ('정재', '비견'): '안정적으로 쌓아온 기반에 경쟁이 끼어드는 해예요. 내 영역을 지키되 불필요한 경쟁에 에너지를 낭비하지 않는 것이 이 해의 전략이에요.',
    ('정재', '겁재'): '안정 대운에 손실 기운이 들어오는 해예요. 지인 금전 거래와 보증은 절대 피하고, 지금까지 쌓아온 재물을 지키는 것이 최우선이에요.',
    ('정재', '식신'): '꾸준한 관리 위에 창의 수익이 더해지는 해예요. 취미나 부업에서 소소한 수익이 생기고, 그것이 복리처럼 쌓이는 흐름이에요.',
    ('정재', '상관'): '안정 기반에 표현 욕구가 더해지는 해예요. 오래 참아왔던 것을 표현할 기회가 오지만, 기존 관계를 해치지 않는 방식으로 풀어야 해요.',
    ('정재', '편재'): '안정 대운에 활발한 재물 기회가 들어오는 해예요. 평소보다 적극적으로 움직여도 좋지만, 정재 기질답게 검증된 방식에서 벗어나지 마세요.',
    ('정재', '정재'): '안정과 성실의 에너지가 두 배로 쌓이는 해예요. 화려하진 않지만 꾸준히 모은 것이 확실하게 불어나는 10년 중 가장 든든한 해예요.',
    ('정재', '편관'): '안정을 원하는데 외부 압박이 들어오는 해예요. 흔들리지 말고 기존 원칙을 유지하면, 압박이 지나간 뒤 더 단단한 기반이 남아요.',
    ('정재', '정관'): '성실함이 공식 인정으로 돌아오는 해예요. 승진·포상·자격 취득 등 오래 쌓아온 것이 공식적으로 평가받는 타이밍이에요.',
    ('정재', '편인'): '실무보다 공부·연구에 관심이 가는 해예요. 배움에 투자하면 나중에 수익으로 돌아오는 구조이니 장기 안목으로 움직이세요.',
    ('정재', '정인'): '귀인이나 조직의 지원으로 재물 기반이 더욱 탄탄해지는 해예요. 혼자 버는 것 외에 받는 것에서도 실질적인 이득이 생겨요.',
    # ══ 편관대운 ══
    ('편관', '비견'): '외부 압박에 자아 고집까지 더해지는 이중 소모의 해예요. 싸울 싸움과 피할 싸움을 냉정하게 구분하지 않으면 체력과 감정이 동시에 바닥나요.',
    ('편관', '겁재'): '압박과 경쟁이 동시에 최고조인 해예요. 모든 전선에서 싸우려 하지 말고, 가장 중요한 한 곳에만 에너지를 집중하는 전략이 필요해요.',
    ('편관', '식신'): '강한 압박 속에서 창의적 돌파구가 열리는 해예요. 정면 돌파보다 다른 방식·다른 경로로 우회하면 의외로 쉽게 풀리는 흐름이에요.',
    ('편관', '상관'): '압박에 반발심까지 겹쳐 충돌 에너지가 폭발하는 해예요. 말과 행동을 극도로 절제하지 않으면 불필요한 적을 만들기 쉬워요.',
    ('편관', '편재'): '도전 속에서 재물 기회가 찾아오는 해예요. 위기를 기회로 바꾸는 편관의 돌파력이 빛나지만, 무리한 확장은 부담이 돼요.',
    ('편관', '정재'): '압박 속에서 안정을 지키려는 해예요. 새로운 시도보다 현재 자리와 수입을 지키는 수비 전략이 이 해에 가장 현명해요.',
    ('편관', '편관'): '압박과 도전이 10년 중 가장 강한 해예요. 버티면 진짜 실력이 남지만, 혼자 감당하지 말고 신뢰할 수 있는 사람과 짐을 나누세요.',
    ('편관', '정관'): '외부 압박이 공식 평가로 이어지는 해예요. 힘든 과정을 버텨낸 것이 승진·인정·자격 취득으로 돌아오는 반전이 있어요.',
    ('편관', '편인'): '압박이 내면 성찰과 직관을 깊게 만드는 해예요. 고독하지만 전문성이 크게 성장하고, 이 시기의 내공이 다음 대운의 핵심 자산이 돼요.',
    ('편관', '정인'): '귀인이나 윗사람의 지원이 압박을 완충해주는 해예요. 혼자 해결하려 하지 말고 도움을 구하는 것이 이 해를 가장 효율적으로 넘기는 방법이에요.',
    # ══ 정관대운 ══
    ('정관', '비견'): '원칙과 자아 독립심이 충돌하는 해예요. 조직이나 공식 룰과 마찰이 생기기 쉬우니, 내 의견은 공식 채널로 절차에 맞게 전달하세요.',
    ('정관', '겁재'): '안정적 대운에 경쟁·손실 기운이 끼어드는 해예요. 조직 내 경쟁이나 이권 다툼이 생길 수 있으니 말을 아끼고 성과로 증명하세요.',
    ('정관', '식신'): '원칙 위에 창의가 더해지는 이상적인 해예요. 규율을 지키면서도 새로운 아이디어가 인정받는 흐름으로, 기획·제안에서 좋은 반응이 와요.',
    ('정관', '상관'): '원칙과 반골 기질이 맞부딪히는 해예요. 옳더라도 방식이 틀리면 역효과가 나는 시기이니, 불만은 공식 절차로 조용히 표현하세요.',
    ('정관', '편재'): '안정적 대운에 재물 활동이 활발해지는 해예요. 공식 경로의 계약·협업·거래에서 좋은 성과가 나오고, 인맥을 통한 기회가 구체화돼요.',
    ('정관', '정재'): '원칙과 성실이 두 배로 쌓이는 해예요. 묵묵히 해온 것이 공식적으로 인정받고, 재물도 안정적으로 쌓이는 10년 중 가장 탄탄한 해예요.',
    ('정관', '편관'): '공식 원칙과 외부 압박이 동시에 오는 해예요. 규율 안에서 압박을 처리하면 오히려 신뢰가 쌓이고, 리더십을 발휘할 기회가 생겨요.',
    ('정관', '정관'): '원칙·인정·공식 포지션 에너지가 극대화되는 해예요. 승진·표창·공식 임명 등 오래 기다려온 인정이 현실이 되는 흐름이에요.',
    ('정관', '편인'): '공식 역할과 내면 탐구가 겹치는 해예요. 배움이나 전문성 강화에 투자하면 현재 포지션이 더욱 탄탄해지는 흐름이에요.',
    ('정관', '정인'): '귀인·윗사람의 지원이 공식 포지션을 강화해주는 해예요. 좋은 평판이 더 좋은 기회를 불러오는 선순환이 만들어지는 시기예요.',
    # ══ 편인대운 ══
    ('편인', '비견'): '고독한 탐구 에너지에 자아 독립심이 더해지는 해예요. 혼자 파고드는 힘이 극대화되지만, 고립이 깊어지지 않도록 주변과의 접점을 유지하세요.',
    ('편인', '겁재'): '고립과 손실 위험이 겹치는 해예요. 충동적인 결정이나 지인 권유의 투자는 이 해에 특히 위험하니, 신중하게 검토하고 움직이세요.',
    ('편인', '식신'): '직관과 창의가 시너지를 내는 해예요. 연구·기획·창작에서 독창적인 결과물이 나오고, 전문성이 외부에서 인정받기 시작하는 흐름이에요.',
    ('편인', '상관'): '직관과 표현 욕구가 겹쳐 창의 에너지가 폭발하는 해예요. 혼자 작업한 것들이 대외적으로 알려지는 기회가 찾아와요.',
    ('편인', '편재'): '아이디어가 재물 기회로 연결되는 해예요. 직관으로 발견한 틈새 시장이 실제 수익이 될 수 있으니 빠르게 검증하고 소규모로 시작하세요.',
    ('편인', '정재'): '깊은 전문성이 안정적 수입으로 연결되는 흐름이에요. 오래 쌓아온 실력이 꾸준한 수입원으로 자리잡는 해예요.',
    ('편인', '편관'): '고독한 탐구와 외부 압박이 겹치는 해예요. 혼자 감당하려 하지 말고 도움을 구하는 것이 이 해를 가장 효율적으로 넘기는 방법이에요.',
    ('편인', '정관'): '직관·전문성이 공식 인정을 받는 해예요. 오래 연구해온 분야에서 자격·논문·공식 평가로 실력이 인정받는 흐름이에요.',
    ('편인', '편인'): '직관과 고독이 10년 중 가장 극대화되는 해예요. 내면 탐구와 전문성은 최고조에 달하지만 고립이 깊어질 수 있으니 소통을 의식적으로 늘리세요.',
    ('편인', '정인'): '직관과 배움이 시너지를 내는 해예요. 좋은 스승이나 귀인을 만나 전문성이 한 단계 도약하는 전환점이 되는 흐름이에요.',
    # ══ 정인대운 ══
    ('정인', '비견'): '지원과 독립 의지가 충돌하는 해예요. 귀인의 도움을 받으면서도 내 방식대로 하고 싶은 욕구가 강해지니, 도움을 받을 때는 감사히 받고 방향만 스스로 결정하세요.',
    ('정인', '겁재'): '귀인의 지원이 경쟁·손실 기운을 막아주는 역할을 하는 해예요. 중요한 결정 전에 신뢰할 수 있는 어른이나 전문가의 의견을 꼭 구하세요.',
    ('정인', '식신'): '배움과 창의가 시너지를 내는 이상적인 해예요. 공부한 것이 바로 성과로 이어지고, 즐기면서 배우는 모든 것이 실력이 되는 흐름이에요.',
    ('정인', '상관'): '배움 욕구와 표현 욕구가 동시에 강해지는 해예요. 배운 것을 콘텐츠나 강의로 풀어내면 외부에서 좋은 반응을 얻는 타이밍이에요.',
    ('정인', '편재'): '지원·배움 위에 재물 기회가 찾아오는 해예요. 전문성이 수익으로 연결되는 흐름이에요. 귀인 소개나 조직 지원으로 새 기회가 열려요.',
    ('정인', '정재'): '배움과 안정이 두 배로 쌓이는 해예요. 실력이 수입으로 안정적으로 정착되고, 귀인의 지지가 재물 기반을 더욱 탄탄하게 만들어줘요.',
    ('정인', '편관'): '귀인이나 윗사람의 지원이 외부 압박을 막아주는 해예요. 혼자 버티려 하지 말고 도움을 구하는 것이 이 해를 가장 효율적으로 넘기는 방법이에요.',
    ('정인', '정관'): '배움과 공식 인정이 맞물리는 해예요. 자격·시험·승진 등 오래 준비해온 것이 공식적으로 결실을 맺는 10년 중 가장 보람 있는 해예요.',
    ('정인', '편인'): '배움 에너지가 두 배로 강해지는 해예요. 깊은 연구와 전문성 탐구에 몰두하기 좋고, 이 시기에 쌓은 지식이 평생 자산이 돼요.',
    ('정인', '정인'): '귀인·지원·배움 에너지가 극대화되는 해예요. 좋은 사람들에게 둘러싸여 실력과 인품이 함께 성장하는 10년 중 가장 따뜻한 해예요.',
}


def _daeun_sewoon_combo(pillars, daeun, target_year):
    """대운 x 세운 조합 분석 텍스트 반환"""
    from saju import get_sewoon, _year_pillar
    ilgan = pillars[2][0]
    ya_oh, ya_name, _, _, _ = get_yongshin(pillars)
    _, _, ki_list = get_gyeokguk(pillars)
    ki_names = [OHAENG_NAMES[k] for k in ki_list]

    # 해당 연도의 대운 찾기
    cur_dae = None
    for age, yr, dg, dj in daeun:
        if yr <= target_year < yr + 10:
            cur_dae = (age, yr, dg, dj)
            break
    if cur_dae is None:
        return ''

    age, yr, dg, dj = cur_dae
    dg_oh = OHAENG_NAMES[OHAENG_IDX[dg]]
    dj_oh = OHAENG_NAMES[OHAENG_IDX_J[dj]]
    dg_ss = get_sipseong(ilgan, OHAENG_IDX[dg], dg % 2)
    dj_ss = get_sipseong(ilgan, OHAENG_IDX_J[dj], JIJI_EUYANG[dj])

    dae_is_yong = (dg_oh == ya_name or dj_oh == ya_name)
    dae_is_ki   = (dg_oh in ki_names or dj_oh in ki_names)

    # 세운 오행
    yg, yj = _year_pillar(target_year)
    yg_oh = OHAENG_NAMES[OHAENG_IDX[yg]]
    yj_oh = OHAENG_NAMES[OHAENG_IDX_J[yj]]
    sew_is_yong = (yg_oh == ya_name or yj_oh == ya_name)
    sew_is_ki   = (yg_oh in ki_names or yj_oh in ki_names)

    # 대운 지지 × 세운 지지 충 여부
    dj_sew_chung = any(frozenset([dj, yj]) == c for c in JIJI_CHUNG)
    dj_sew_hap   = frozenset([dj, yj]) in YUKAHP

    # 조합 메시지
    _combo_map = {
        (True,  False, True,  False): ('최길', '대운·세운 모두 용신이에요. 인생에서 손꼽히는 전성기예요. 크게 움직여도 좋은 해예요.'),
        (True,  False, False, True ): ('주의', '좋은 대운이 기신 세운을 상당 부분 막아줘요. 신중하게 움직이면 피해를 크게 줄일 수 있어요.'),
        (False, True,  True,  False): ('반전', '기신 대운이지만 세운이 용신이에요. 올해만큼은 숨통이 트이고 움직일 기회가 찾아와요.'),
        (False, True,  False, True ): ('수비', '대운·세운 모두 기신이에요. 올해는 안정 유지와 수비 전략이 최선이에요. 큰 도전은 내년 이후로.'),
        (True,  False, False, False): ('안정', '용신 대운이 탄탄하게 받쳐줘요. 세운이 중립이니 무리 없이 안정적으로 전진하는 해예요.'),
        (False, True,  False, False): ('완충', '기신 대운 속에서 세운이 중립이에요. 크게 나쁘지는 않지만 무리한 확장은 피하는 게 좋아요.'),
        (False, False, True,  False): ('순풍', '세운 용신이 이 해를 이끌어줘요. 대운이 중립이니 세운의 흐름에 맞게 적극 움직이세요.'),
        (False, False, False, True ): ('경계', '세운 기신에 주의가 필요한 해예요. 대운이 중립이라 버텨낼 수 있지만 중요 결정은 신중하게.'),
        (False, False, False, False): ('평온', '대운·세운 모두 중립이에요. 급격한 변화 없이 꾸준히 쌓아가기 좋은 해예요.'),
    }
    key = (dae_is_yong, dae_is_ki, sew_is_yong, sew_is_ki)
    label, msg = _combo_map.get(key, ('', ''))

    # 충/합 보조 설명
    extra = ''
    if dj_sew_chung:
        extra = f'  \n> ⚡ 대운 지지({JIJI[dj]})와 세운 지지({JIJI[yj]})가 **충(冲)**이에요. 이사·직장 변동·관계 변화가 생길 수 있어요.'
    elif dj_sew_hap:
        extra = f'  \n> 🤝 대운 지지({JIJI[dj]})와 세운 지지({JIJI[yj]})가 **합(合)**이에요. 안정적으로 흘러가는 흐름이에요.'

    # 십성 증폭 (대운 × 세운 같은 십성)
    amplify = ''
    if dg_ss == get_sipseong(ilgan, OHAENG_IDX[yg], yg % 2):
        amplify = f' **{dg_ss}** 에너지가 대운·세운 양쪽에서 겹쳐 이 해에 특히 강하게 작용해요.'

    if not label:
        return ''

    cross_text = _DAEUN_SEWOON_CROSS.get((dg_ss, get_sipseong(ilgan, OHAENG_IDX[yg], yg % 2)), '')

    lines = [
        '---',
        f'🌊 **대운 맥락** — {CHEONGAN[dg]}{JIJI[dj]} 대운({age}세~) × {target_year}년 세운',
        '',
        f'**[ {label} ]** {msg}{amplify}',
    ]
    # 십성 조합 문구는 용신·기신을 모르고 쓴 것 — 기신이 걸린 해에는 빼거나 단서를 붙인다
    if cross_text and label == '수비':
        cross_text = ''
    elif cross_text and label in ('주의', '경계', '완충'):
        cross_text += ' 다만 기신이 걸려 있어 이 흐름은 기대보다 약하게 나타나요.'
    if cross_text:
        lines.append(f'> {cross_text}')
    if extra:
        lines.append(extra)
    lines.append('')
    return '\n'.join(lines)


_COMBO_CHIP = {
    '최길': ('#065f46', '#d1fae5', '#34d399'),
    '순풍': ('#065f46', '#ecfdf5', '#6ee7b7'),
    '안정': ('#166534', '#f0fdf4', '#86efac'),
    '반전': ('#1e40af', '#eff6ff', '#93c5fd'),
    '완충': ('#6d28d9', '#f5f3ff', '#c4b5fd'),
    '경계': ('#c2410c', '#fff7ed', '#fed7aa'),
    '주의': ('#991b1b', '#fff1f2', '#fca5a5'),
    '수비': ('#9d174d', '#fce7f3', '#f9a8d4'),
}

def _get_combo_label(pillars, daeun, target_year):
    ilgan = pillars[2][0]
    ya_oh, ya_name, _, _, _ = get_yongshin(pillars)
    _, _, ki_list = get_gyeokguk(pillars)
    ki_names = [OHAENG_NAMES[k] for k in ki_list]
    cur_dae = None
    for _a, _yr, _dg, _dj in daeun:
        if _yr <= target_year < _yr + 10:
            cur_dae = (_dg, _dj); break
    if cur_dae is None:
        return ''
    _dg, _dj = cur_dae
    dae_is_yong = (OHAENG_NAMES[OHAENG_IDX[_dg]] == ya_name or OHAENG_NAMES[OHAENG_IDX_J[_dj]] == ya_name)
    dae_is_ki   = (OHAENG_NAMES[OHAENG_IDX[_dg]] in ki_names or OHAENG_NAMES[OHAENG_IDX_J[_dj]] in ki_names)
    _yg, _yj = _year_pillar(target_year)
    sew_is_yong = (OHAENG_NAMES[OHAENG_IDX[_yg]] == ya_name or OHAENG_NAMES[OHAENG_IDX_J[_yj]] == ya_name)
    sew_is_ki   = (OHAENG_NAMES[OHAENG_IDX[_yg]] in ki_names or OHAENG_NAMES[OHAENG_IDX_J[_yj]] in ki_names)
    return {
        (True,False,True,False):'최길',(True,False,False,True):'주의',
        (False,True,True,False):'반전',(False,True,False,True):'수비',
        (True,False,False,False):'안정',(False,True,False,False):'완충',
        (False,False,True,False):'순풍',(False,False,False,True):'경계',
    }.get((dae_is_yong, dae_is_ki, sew_is_yong, sew_is_ki), '')

# 일지(日支)별 배우자 자리 데이터
_ILJI_SPOUSE = {
    0:  {'name':'子(자)', 'desc':'총명하고 사교적이에요. 감수성이 풍부하고 섬세한 감각을 가진 타입으로, 겉은 활발해 보여도 내면에 깊은 감정이 흐르는 복합적인 매력이 있어요.', 'style':'지적 대화와 감정 공감을 중시해요. 함께 새로운 것을 탐구하는 관계에서 활력이 생겨요.', 'hap_ji':1,  'chung_ji':6},
    1:  {'name':'丑(축)', 'desc':'성실하고 꼼꼼하며 안정을 추구해요. 겉은 무뚝뚝해 보여도 속은 따뜻하고 책임감이 강한 타입이에요. 묵묵히 헌신하는 스타일이에요.', 'style':'티는 잘 안 내지만 조용히 노력하고 헌신해요. 신뢰를 쌓는 데 시간이 걸리지만 오래 가는 관계예요.', 'hap_ji':0,  'chung_ji':7},
    2:  {'name':'寅(인)', 'desc':'활동적이고 리더십이 강해요. 솔직하고 직선적이며 독립심이 강한 타입이에요. 함께 있으면 에너지가 넘치고 진취적인 분위기가 만들어져요.', 'style':'서로 각자의 영역을 존중하며 함께 성장하는 관계가 맞아요. 고집이 있는 편이라 솔직한 소통이 중요해요.', 'hap_ji':11, 'chung_ji':8},
    3:  {'name':'卯(묘)', 'desc':'섬세하고 예술적 감각이 있어요. 감성이 풍부하고 순수하며 상대의 마음을 잘 읽고 배려하는 따뜻한 타입이에요.', 'style':'감정 교류가 깊은 관계예요. 일상 속 작은 것에도 의미를 부여하며 공감하는 시간이 관계를 키워줘요.', 'hap_ji':10, 'chung_ji':9},
    4:  {'name':'辰(진)', 'desc':'포용력이 넓고 현실적이에요. 든든한 버팀목이 되어주는 깊은 내면의 힘을 가진 타입이에요. 묵직하고 신중하며 한번 결정하면 흔들리지 않아요.', 'style':'신뢰를 쌓는 데 시간이 걸리지만 쌓이면 매우 탄탄한 관계가 돼요. 실용적인 대화와 공동 목표가 관계를 강하게 해요.', 'hap_ji':9,  'chung_ji':10},
    5:  {'name':'巳(사)', 'desc':'지적이고 계획적이에요. 우아하고 세련되며 내면에 강한 의지와 고집이 있는 타입이에요. 생각이 깊고 신중하게 행동해요.', 'style':'서로의 지적 성취를 응원하는 관계가 잘 맞아요. 지적 공감대가 있어야 관계가 깊어질 수 있어요.', 'hap_ji':8,  'chung_ji':11},
    6:  {'name':'午(오)', 'desc':'열정적이고 활발해요. 솔직하고 카리스마 있으며 감정 표현이 직접적인 타입이에요. 강한 에너지로 주변에 활기를 불어넣어요.', 'style':'서로의 열정이 시너지를 내는 관계예요. 감정 기복이 클 수 있어 서로를 진정시켜주는 여유가 필요해요.', 'hap_ji':7,  'chung_ji':0},
    7:  {'name':'未(미)', 'desc':'온화하고 배려심이 깊어요. 예술적 감각과 따뜻한 마음을 가진 타입으로, 주변 사람에게 편안함과 포근함을 주는 분위기가 있어요.', 'style':'서로를 따뜻하게 감싸주는 안정적인 관계예요. 감정을 솔직하게 나누는 대화가 관계를 더욱 깊게 만들어줘요.', 'hap_ji':6,  'chung_ji':1},
    8:  {'name':'申(신)', 'desc':'영리하고 분석적이에요. 유연하고 재치 있으며 상황 판단력이 빠른 타입이에요. 적응력이 뛰어나고 다양한 분야에 재능을 보여요.', 'style':'지적 자극과 유머가 있는 관계가 잘 맞아요. 변화에 유연하게 대처하며 함께 새로운 도전을 즐기는 관계예요.', 'hap_ji':5,  'chung_ji':2},
    9:  {'name':'酉(유)', 'desc':'세련되고 완벽주의 성향이 있어요. 섬세하고 미적 감각이 뛰어나며 자신만의 기준이 뚜렷한 타입이에요. 꼼꼼하게 처리하는 스타일이에요.', 'style':'서로의 기준을 존중하는 관계예요. 세심하게 챙겨주는 배려가 관계를 단단하게 만들어줘요.', 'hap_ji':4,  'chung_ji':3},
    10: {'name':'戌(술)', 'desc':'의리 있고 충직해요. 진지하고 헌신적이며 한번 마음을 준 사람에게 깊이 헌신하는 타입이에요. 신뢰를 매우 중요하게 생각해요.', 'style':'신의와 믿음을 바탕으로 한 깊은 관계예요. 장기적인 동반자로 함께하는 것을 진지하게 소중히 여기는 관계예요.', 'hap_ji':3,  'chung_ji':4},
    11: {'name':'亥(해)', 'desc':'자유롭고 지혜로워요. 포용력과 공감 능력이 뛰어나며 넓은 시야를 가진 타입이에요. 깊은 사유와 따뜻한 감성이 공존하는 매력이 있어요.', 'style':'서로의 자유를 존중하면서도 깊은 유대감을 나누는 관계예요. 감정보다 이해와 공감이 관계의 뿌리가 돼요.', 'hap_ji':2,  'chung_ji':5},
}

_UNSUNG_SPOUSE_DESC = {
    '장생': ('🌱', '배우자 자리가 성장하는 에너지예요. 배우자가 함께 발전하는 긍정적 시너지를 가져다줘요.'),
    '목욕': ('✨', '배우자 자리에 감각적 매력이 있어요. 배우자가 매력적이지만 감정 기복이 있을 수 있어, 서로의 감성을 이해하는 게 중요해요.'),
    '관대': ('🎓', '배우자 자리가 활발한 에너지예요. 배우자가 사회적으로 적극적이고 의욕이 넘치는 타입이에요.'),
    '건록': ('💼', '배우자 자리가 자립적 에너지예요. 배우자가 독립심이 강하고 스스로 길을 개척하는 타입이에요. 서로의 영역을 존중하는 것이 핵심이에요.'),
    '제왕': ('👑', '배우자 자리가 강력한 에너지예요. 배우자가 강한 카리스마와 에너지를 가진 타입이에요. 강한 개성이 부딪히지 않도록 상호 존중이 중요해요.'),
    '쇠':   ('🍃', '배우자 자리가 안정적 에너지예요. 배우자가 노련하고 차분한 분위기를 가졌어요. 신중하고 안정적인 관계가 이어져요.'),
    '병':   ('🌙', '배우자 자리에 섬세한 에너지가 있어요. 배우자가 감수성이 풍부하고 내면이 깊은 타입이에요. 서로 섬세하게 배려하는 관계가 중요해요.'),
    '사':   ('🕊️', '배우자 자리에 변화의 에너지가 있어요. 배우자와의 인연이 특별하고 깊지만, 관계에서 변화를 함께 넘기는 인내가 필요해요.'),
    '묘':   ('🌿', '배우자 자리에 숙명적 에너지가 있어요. 배우자와의 인연이 깊은 인연으로 이어지는 구조예요. 서로를 깊이 이해하는 관계예요.'),
    '절':   ('🌊', '배우자 자리에 변화의 에너지가 있어요. 배우자와의 인연에 변화가 생길 수 있어요. 인연을 소중히 지키는 노력이 필요해요.'),
    '태':   ('🌸', '배우자 자리에 시작의 에너지가 있어요. 배우자와 함께 새로운 시작을 만들어가는 관계예요.'),
    '양':   ('🌼', '배우자 자리에 따뜻한 에너지가 있어요. 배우자가 포용력 있고 따뜻한 타입이에요. 서로를 성장시켜주는 관계가 펼쳐져요.'),
}

_ILJI_SIPSEONG_DESC = {
    '비견': ('🤝', '배우자가 나와 비슷한 에너지를 가진 타입이에요. 동등한 관계를 추구하지만 경쟁의식이 생기기 쉬워요. 각자의 영역을 인정하는 것이 핵심이에요.'),
    '겁재': ('⚔️', '배우자가 강한 자존심과 주도성을 가진 타입이에요. 관계에서 주도권 경쟁이 생기기 쉬워요. 역할 분담이 명확할수록 관계가 안정돼요.'),
    '식신': ('🎨', '배우자가 재능 있고 여유로운 타입이에요. 삶을 즐길 줄 알고 창의적이에요. 함께 있으면 편안하고 풍요로운 에너지가 흘러요.'),
    '상관': ('🎭', '배우자가 개성 강하고 자유로운 영혼 타입이에요. 재능이 넘치지만 틀에 얽매이기 싫어해요. 자유를 주는 것이 관계의 핵심이에요.'),
    '편재': ('💫', '배우자가 사교적이고 활동적이에요. 재물 감각이 있고 외향적인 매력을 지닌 타입이에요. 넓은 인맥이 강점이에요.'),
    '정재': ('🏡', '배우자가 성실하고 현실적이에요. 안정을 중시하고 책임감이 강해요. 가정적이고 믿음직한 동반자예요.'),
    '편관': ('⚡', '배우자가 카리스마 있고 강렬해요. 강한 추진력을 가진 타입이에요. 때로 압박감을 줄 수 있으니 서로 여백이 필요해요.'),
    '정관': ('🏛️', '배우자가 원칙적이고 책임감이 강해요. 사회적으로 신뢰받는 타입으로 안정적인 관계를 만들어줘요.'),
    '편인': ('📚', '배우자가 독특하고 학문적이에요. 자신만의 세계가 뚜렷한 타입이에요. 감정 표현보다 지적 교감을 더 중요하게 여겨요.'),
    '정인': ('🌸', '배우자가 포용력 있고 따뜻해요. 안정적인 타입으로 배려심이 깊어요. 정서적 안정감을 주는 동반자예요.'),
}

def _render_baewuja_section(pillars, gender, rel_status='솔로'):
    ilgan = pillars[2][0]
    ilji  = pillars[2][1]
    sp    = _ILJI_SPOUSE[ilji]
    unsung = get_12unsung(ilgan, ilji)
    us_icon, us_desc = _UNSUNG_SPOUSE_DESC.get(unsung, ('', ''))
    hap_name   = _ILJI_SPOUSE[sp['hap_ji']]['name']
    chung_name = _ILJI_SPOUSE[sp['chung_ji']]['name']
    _bae_labels = {
        '기혼':  ('남편', '아내'),
        '동거':  ('파트너', '파트너'),
        '연애중': ('남자친구', '여자친구'),
    }
    _lbl = _bae_labels.get(rel_status, ('미래 인연', '미래 인연'))
    gender_str = _lbl[0] if gender == '여' else _lbl[1]

    # 일지 정기 십성 계산
    jjgan_idx = JIJANGAN_IDX[ilji][-1]
    jjgan_oh  = OHAENG_IDX[jjgan_idx]
    ss        = get_sipseong(ilgan, jjgan_oh, jjgan_idx % 2)
    ss_icon, ss_desc = _ILJI_SIPSEONG_DESC.get(ss, ('', ''))

    # 배우자 궁 충 손상 여부
    chung_ji_idx = (ilji + 6) % 12
    other_jijis  = [pillars[i][1] for i in range(len(pillars)) if i != 2]
    is_chung_dmg = chung_ji_idx in other_jijis

    # 배우자성 직접 해당 여부 (남=재성, 여=관성)
    bae_ss_set   = {'편재', '정재'} if gender != '여' else {'편관', '정관'}
    is_bae_direct = ss in bae_ss_set
    bae_nm       = '처성' if gender != '여' else '부성'

    chung_tag = '<span style="color:#dc2626;font-weight:700;">&nbsp;⚡ 배우자 궁 충</span>' if is_chung_dmg else ''
    st.markdown(
        f'<div style="background:linear-gradient(135deg,#fdf4ff,#ede9fe);border:1px solid #c4b5fd;'
        f'border-radius:12px;padding:14px 18px;margin-bottom:12px;">'
        f'<div style="font-size:0.75rem;font-weight:700;color:#7c3aed;margin-bottom:4px;">💍 배우자 자리(日支宮)</div>'
        f'<div style="font-size:1.1rem;font-weight:800;color:#374151;">{JIJI[ilji]} — {sp["name"]}</div>'
        f'<div style="font-size:0.8rem;color:#6b7280;margin-top:2px;">'
        f'십이운성: <b>{unsung}</b> {us_icon} &nbsp;·&nbsp; 일지 십성: <b>{ss}</b> {ss_icon}{chung_tag}'
        f'</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown(f'**{gender_str} 성향**\n\n{sp["desc"]}')
    st.markdown(f'**관계 스타일**\n\n{sp["style"]}')
    if us_desc:
        st.markdown(f'**배우자 자리 에너지**\n\n{us_desc}')

    # 일지 십성 기반 배우자 특성
    if ss_desc:
        tag_col = '#7c3aed' if is_bae_direct else '#374151'
        tag_bg  = '#f5f3ff' if is_bae_direct else '#f9fafb'
        tag_bd  = '#c4b5fd' if is_bae_direct else '#e5e7eb'
        direct_tag = (
            f'<span style="font-size:0.7rem;background:#ede9fe;color:#7c3aed;'
            f'border-radius:4px;padding:1px 7px;margin-left:6px;font-weight:700;">'
            f'{bae_nm} 직접 해당</span>'
        ) if is_bae_direct else ''
        st.markdown(
            f'<div style="background:{tag_bg};border:1px solid {tag_bd};border-radius:10px;'
            f'padding:12px 16px;margin:10px 0;">'
            f'<div style="font-size:0.78rem;font-weight:700;color:{tag_col};margin-bottom:4px;">'
            f'{ss_icon} 일지 십성 — {ss}{direct_tag}</div>'
            f'<div style="font-size:0.83rem;color:#374151;line-height:1.6;">{ss_desc}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    # 배우자 궁 충 손상 경고
    if is_chung_dmg:
        st.markdown(
            f'<div style="background:#fff1f2;border:1px solid #fca5a5;border-radius:10px;'
            f'padding:12px 16px;margin:10px 0;">'
            f'<div style="font-size:0.78rem;font-weight:700;color:#b91c1c;margin-bottom:4px;">⚡ 배우자 궁 충(冲) 손상</div>'
            f'<div style="font-size:0.83rem;color:#374151;line-height:1.6;">'
            f'일지 {JIJI[ilji]}이 사주 내 {JIJI[chung_ji_idx]}와 충을 이루고 있어요. '
            f'배우자 자리가 흔들려 결혼·관계 유지에 불안정함이 나타날 수 있어요. '
            f'이별이나 갈등을 반복하기 쉬운 구조이므로 소통과 배려를 의식적으로 챙겨야 해요.'
            f'</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown('')
    col_a, col_b = st.columns(2)
    col_a.markdown(
        f'<div style="background:#eff6ff;border:1px solid #bfdbfe;border-radius:10px;padding:10px 14px;">'
        f'<div style="font-size:0.72rem;font-weight:700;color:#1d4ed8;margin-bottom:4px;">🤝 합이 되는 인연</div>'
        f'<div style="font-size:0.85rem;color:#374151;">일지가 <b>{hap_name}</b>인 이성과<br>자연스럽게 끌리고 합이 이루어져요.</div>'
        f'</div>', unsafe_allow_html=True)
    col_b.markdown(
        f'<div style="background:#fff7ed;border:1px solid #fed7aa;border-radius:10px;padding:10px 14px;">'
        f'<div style="font-size:0.72rem;font-weight:700;color:#c2410c;margin-bottom:4px;">⚡ 충이 되는 인연</div>'
        f'<div style="font-size:0.85rem;color:#374151;">일지가 <b>{chung_name}</b>인 이성과는<br>에너지 충돌이 생기기 쉬워요.</div>'
        f'</div>', unsafe_allow_html=True)

# ilju extra data
_ILJU_EXTRA = {
    (0,0):  {'kw':['개척정신','지적호기심','헌신적'],'health':'간·담·눈  /  신장·방광 이중 관리','wealth':'지식·기획 기반 수입, 꾸준한 장기 축적형'},
    (0,2):  {'kw':['독립심','카리스마','원칙주의'],'health':'간·근육·힘줄  /  과로 면역 저하 주의','wealth':'자수성가형, 사업·창업에서 큰 성과'},
    (0,4):  {'kw':['포용력','전문성','안정감'],'health':'간·담  /  소화기·관절 이중 주의','wealth':'전문직·부동산 꾸준 축적, 급변보다 안정 지향'},
    (0,6):  {'kw':['열정','표현력','솔직함'],'health':'간·담  /  심장·혈압·체력 소모 주의','wealth':'교육·미디어·콘텐츠 기반, 활동할수록 수입 증가'},
    (0,8):  {'kw':['분석력','위기대처','냉철함'],'health':'간·담  /  폐·기관지·스트레스성 질환 주의','wealth':'IT·금융·의료 분야 강세, 도전 환경에서 성과 극대화'},
    (0,10): {'kw':['원칙주의','완벽주의','고독'],'health':'간·담  /  위장·피부·과로 주의','wealth':'연구·전문직 장기 축적, 투기성 투자 불리'},
    (1,1):  {'kw':['생명력','인내','현실감각'],'health':'간·근육  /  관절·소화기·냉증 주의','wealth':'재물 관리 탁월, 꾸준한 저축·부동산 친화적'},
    (1,3):  {'kw':['창의성','감성','적응력'],'health':'간·담·눈  /  신경계·피로 누적 주의','wealth':'예술·콘텐츠·교육 기반, 좋아하는 것이 수익'},
    (1,5):  {'kw':['전략적','신비감','집중력'],'health':'간·근육  /  심장·혈압·소화기 주의','wealth':'금융·법률·기획 강세, 조용히 쌓다 한번에 성과'},
    (1,7):  {'kw':['따뜻함','배려','감성'],'health':'간·담  /  소화기·면역·피로 주의','wealth':'서비스·복지·상담 강세, 꾸준하고 안정적 수입'},
    (1,9):  {'kw':['완벽주의','자존감','세련됨'],'health':'간·근육  /  폐·대장·피부·뼈 주의','wealth':'기술·패션·보석 강세, 고품질 기준이 고수익으로'},
    (1,11): {'kw':['이상주의','낭만','지적감성'],'health':'간·담  /  신장·방광·호르몬 주의','wealth':'학문·예술·철학 기반, 이상을 현실로 연결이 핵심'},
    (2,0):  {'kw':['열정','지혜','리더십'],'health':'심장·혈관·뇌  /  신장·방광·부종 주의','wealth':'교육·방송·리더십 포지션 강세, 재물 기복 있으나 회복 빠름'},
    (2,2):  {'kw':['태양형','카리스마','추진력'],'health':'심장·혈압·뇌혈관  /  간·근육 과로 주의','wealth':'사업·공직·리더형 직종 강세, 직관적 투자 성향'},
    (2,4):  {'kw':['포용력','다재다능','리더형'],'health':'심장·혈관  /  소화기·피부·관절 주의','wealth':'다방면 재능으로 다각도 수입, 부동산 친화적'},
    (2,6):  {'kw':['극열','열정','솔직담백'],'health':'심장·혈압·뇌혈관 집중 관리  /  여름 특히 주의','wealth':'에너지 기반 직종 강세, 재물 들어오고 나감이 활발'},
    (2,8):  {'kw':['분석력','냉철함','변화적응'],'health':'심장·혈관  /  폐·기관지·피부 주의','wealth':'IT·금융·분석직 강세, 변화 속 기회 포착 능력 탁월'},
    (2,10): {'kw':['원칙','고집','전문성'],'health':'심장·혈관  /  위장·피부·건조증 주의','wealth':'법률·종교·연구 강세, 전문성 깊어질수록 수입 안정'},
    (3,1):  {'kw':['섬세함','인내','현실적'],'health':'심장·소장  /  관절·소화기·냉증 주의','wealth':'꾸준한 저축형, 안정적 직장 기반 수입 유리'},
    (3,3):  {'kw':['감수성','창의','따뜻함'],'health':'심장·혈관  /  간·담·눈 피로 주의','wealth':'예술·감성 기반 수입, 창작물이 장기 자산'},
    (3,5):  {'kw':['열정','집중력','욕망'],'health':'심장·혈압 과부하  /  소화기 화기 주의','wealth':'금융·기획·비즈니스 강세, 집중력이 재물을 끌어당김'},
    (3,7):  {'kw':['감성지능','따뜻함','예술성'],'health':'심장·소장  /  소화기·면역·과로 주의','wealth':'서비스·상담·예술 강세, 진심이 고객을 만드는 형'},
    (3,9):  {'kw':['섬세함','완벽주의','고집'],'health':'심장·혈관  /  폐·대장·뼈·피부 주의','wealth':'기술·예술 강세, 완성도 높은 결과물이 프리미엄 수익'},
    (3,11): {'kw':['지혜','낭만','이상주의'],'health':'심장·소장  /  신장·방광·호르몬 주의','wealth':'학문·상담·예술 기반, 진심 어린 전문성이 장기 자산'},
    (4,0):  {'kw':['믿음직함','포용력','중용'],'health':'위장·비장·소화기  /  신장·방광·부종 주의','wealth':'안정 지향형, 부동산·금융·공직에서 꾸준 축적'},
    (4,2):  {'kw':['대범함','리더십','도전정신'],'health':'위장·소화기  /  간·근육·과로 주의','wealth':'사업·리더십 직종 강세, 큰 그림을 그리는 투자 성향'},
    (4,4):  {'kw':['고집','저력','묵직함'],'health':'위장·비장·소화기 집중 관리  /  토 중복 주의','wealth':'부동산·건설·토지 강세, 장기 보유 전략이 유리'},
    (4,6):  {'kw':['열정','리더십','직선적'],'health':'위장·소화기  /  심장·혈압·체력 소모 주의','wealth':'공직·에너지 기반 강세, 재물 흐름 활발하고 씀씀이도 큼'},
    (4,8):  {'kw':['실용적','분석력','변화적응'],'health':'위장·소화기  /  폐·기관지·호흡기 주의','wealth':'IT·물류·금융 강세, 변화하는 환경에서 기회 빠르게 포착'},
    (4,10): {'kw':['원칙','완고함','인내'],'health':'위장·비장·피부  /  건조증·과로 주의','wealth':'부동산·법조·연구 강세, 오래 쌓은 것이 큰 자산'},
    (5,1):  {'kw':['성실','현실감각','인내'],'health':'위장·비장 집중 관리  /  관절·냉증·소화불량 주의','wealth':'재물 관리 최상, 꾸준한 저축·부동산 축적형'},
    (5,3):  {'kw':['감성','배려','유연성'],'health':'위장·소화기  /  간·담·신경계 피로 주의','wealth':'서비스·교육·예술 기반, 관계에서 수입이 생기는 형'},
    (5,5):  {'kw':['집중력','전략적','현실적'],'health':'위장·소화기  /  심장·혈압·화기 주의','wealth':'금융·사업·전략 기획 강세, 목표 지향적 재물 축적'},
    (5,7):  {'kw':['섬세함','포용력','온화함'],'health':'위장·비장·소화기 집중 관리  /  토 중복 주의','wealth':'안정적 수입 기반, 음식·복지·상담 분야 친화적'},
    (5,9):  {'kw':['정밀함','자존감','완성도'],'health':'위장·소화기  /  폐·대장·피부 주의','wealth':'기술·품질 기반 수입, 완성도가 프리미엄 수익 창출'},
    (5,11): {'kw':['지혜','이상주의','학문'],'health':'위장·소화기  /  신장·방광·호르몬 주의','wealth':'학문·연구·상담 기반, 전문 지식이 최고의 재물 도구'},
    (6,0):  {'kw':['의지','지혜','냉철함'],'health':'폐·대장·기관지  /  신장·방광·부종 주의','wealth':'금융·IT·전략 강세, 지식과 실행력 결합이 큰 성과'},
    (6,2):  {'kw':['카리스마','도전정신','직선적'],'health':'폐·대장·피부  /  간·근육·과로 주의','wealth':'사업·무역·스포츠 강세, 거침없이 도전해 재물 창출'},
    (6,4):  {'kw':['포용력','전문성','저력'],'health':'폐·기관지·피부  /  소화기·관절 주의','wealth':'부동산·기술·법조 강세, 탄탄한 기반 위 꾸준 축적'},
    (6,6):  {'kw':['열정','충동','추진력'],'health':'폐·대장  /  심장·혈압·체력 소모 집중 주의','wealth':'활동적·에너지 기반 강세, 재물 들어오고 나감이 빠른 형'},
    (6,8):  {'kw':['완벽주의','냉철함','독립'],'health':'폐·기관지·피부·뼈 집중 관리  /  금 중복 주의','wealth':'기술·의료·금융 강세, 기준 높아 고수익 지향'},
    (6,10): {'kw':['원칙','고독','전문성'],'health':'폐·대장·피부  /  위장·건조증 주의','wealth':'법률·연구·기술 강세, 한 분야 깊이 파면 큰 수익'},
    (7,1):  {'kw':['섬세함','인내','냉철함'],'health':'폐·대장·피부  /  관절·냉증·소화기 주의','wealth':'재물 관리 탁월, 보석·미용·정밀 기술 강세'},
    (7,3):  {'kw':['예술성','감수성','유연성'],'health':'폐·기관지·피부  /  간·담·눈 피로 주의','wealth':'예술·패션·콘텐츠 기반, 감각이 수익으로 직결'},
    (7,5):  {'kw':['전략적','날카로움','집중력'],'health':'폐·대장·피부  /  심장·혈압·소화기 주의','wealth':'금융·법률·전략 강세, 판단력이 재물의 핵심 무기'},
    (7,7):  {'kw':['온화함','감성','배려'],'health':'폐·기관지·피부  /  소화기·면역 주의','wealth':'서비스·예술·상담 강세, 사람 중심으로 수익 창출'},
    (7,9):  {'kw':['완벽주의','자존심','정밀함'],'health':'폐·대장·뼈·피부 집중 관리  /  금 중복 주의','wealth':'기술·의료·보석 최강, 완성도가 프리미엄 가치'},
    (7,11): {'kw':['지혜','낭만','예술성'],'health':'폐·대장·피부  /  신장·방광·호르몬 주의','wealth':'학문·예술·상담 기반, 전문성과 감성 결합이 수익원'},
    (8,0):  {'kw':['지혜','통찰력','유연성'],'health':'신장·방광·골수 집중 관리  /  수 중복 주의','wealth':'정보·금융·전략 기반, 흐름 읽는 능력이 최고 재테크'},
    (8,2):  {'kw':['활동력','다재다능','도전'],'health':'신장·방광  /  간·근육·과로 주의','wealth':'무역·사업·IT 강세, 활동이 많을수록 수입도 증가'},
    (8,4):  {'kw':['포용력','저력','다양성'],'health':'신장·방광  /  소화기·관절·피부 주의','wealth':'부동산·금융·법조 강세, 내부에 쌓인 자원이 큰 힘'},
    (8,6):  {'kw':['열정','충돌','다이나믹'],'health':'신장·방광  /  심장·혈압·탈수 주의','wealth':'활발한 수입·지출 반복, 재물 흐름이 빠른 역동형'},
    (8,8):  {'kw':['지혜','분석력','변화'],'health':'신장·방광  /  폐·기관지·호흡기 주의','wealth':'IT·금융·전략 강세, 변화 환경에서 수익 기회 포착'},
    (8,10): {'kw':['원칙','고집','깊이'],'health':'신장·방광  /  위장·피부·건조증 주의','wealth':'법조·연구·전문직 강세, 장기 축적으로 노년 자산 탄탄'},
    (9,1):  {'kw':['인내','현실감각','꼼꼼함'],'health':'신장·방광·생식기  /  관절·냉증·소화기 주의','wealth':'재물 관리 탁월, 부동산·금융 장기 축적형'},
    (9,3):  {'kw':['감성','창의','유연성'],'health':'신장·방광  /  간·담·눈·신경 피로 주의','wealth':'예술·콘텐츠·교육 기반, 감성이 수익으로 연결'},
    (9,5):  {'kw':['집중력','신비감','전략적'],'health':'신장·방광·호르몬  /  심장·혈압 주의','wealth':'금융·기획·전략 강세, 조용한 실행으로 큰 성과'},
    (9,7):  {'kw':['감성지능','온화함','배려'],'health':'신장·방광  /  소화기·면역·피로 주의','wealth':'상담·서비스·복지 강세, 진심이 수익을 만드는 형'},
    (9,9):  {'kw':['섬세함','완벽주의','정밀함'],'health':'신장·방광·골수  /  폐·대장·뼈 주의','wealth':'정밀 기술·금융·의료 강세, 완성도 높은 결과물이 고수익'},
    (9,11): {'kw':['지혜','이상주의','내면깊이'],'health':'신장·방광·생식기 집중 관리  /  수 중복 주의','wealth':'학문·철학·상담·예술 기반, 깊은 전문성이 최고 자산'},
}

_ILJU_CORE = {
    (0,0):  '지적 호기심과 추진력으로 선두를 이끄는 헌신적 개척자',
    (0,2):  '강한 독립심과 카리스마로 자신의 길을 개척하는 원칙주의 자수성가형',
    (0,4):  '깊은 전문성과 포용력으로 든든한 안정을 만드는 큰 그릇',
    (0,6):  '뜨거운 열정과 탁월한 표현력으로 무대를 장악하는 솔직한 리더',
    (0,8):  '냉철한 분석력으로 위기를 기회로 바꾸는 전략적 실행가',
    (0,10): '원칙과 완벽주의로 고독하게 전문성을 쌓아가는 고집스러운 장인',
    (1,1):  '끈질긴 생명력과 인내로 현실을 탄탄하게 쌓아가는 실용주의자',
    (1,3):  '풍부한 감성과 창의성으로 세상과 유연하게 소통하는 예술가형',
    (1,5):  '신비로운 집중력과 전략으로 조용히 목표를 달성하는 숨은 강자',
    (1,7):  '따뜻한 배려와 감성으로 주변 사람을 품는 인화(人和)의 달인',
    (1,9):  '높은 자존감과 완벽주의로 세련되게 빛나는 보석형 인물',
    (1,11): '낭만적 이상과 지적 감성으로 깊은 세계를 탐구하는 철학자형',
    (2,0):  '열정적 지혜와 리더십으로 주변을 밝히는 태양 같은 존재',
    (2,2):  '타고난 카리스마와 강력한 추진력으로 집단을 이끄는 태양형 리더',
    (2,4):  '다재다능한 포용력으로 모든 것을 아우르는 전방위 리더',
    (2,6):  '극렬한 열정과 솔직한 직진으로 강렬한 존재감을 발하는 불꽃형',
    (2,8):  '냉철한 분석력과 뛰어난 변화 적응력으로 기회를 창출하는 전략가',
    (2,10): '굳은 원칙과 고집으로 한 분야의 권위자가 되는 전문가형',
    (3,1):  '섬세한 인내와 현실 감각으로 꾸준히 기반을 다지는 안정형',
    (3,3):  '풍부한 감수성과 창의력으로 따뜻한 세계를 만드는 감성 예술가',
    (3,5):  '강렬한 집중력과 뜨거운 열정으로 욕망을 현실로 만드는 실행가',
    (3,7):  '높은 감성 지능과 따뜻한 예술성으로 사람의 마음을 움직이는 인물',
    (3,9):  '섬세한 완벽주의와 강한 자존심으로 최고를 추구하는 장인',
    (3,11): '낭만적 지혜와 이상주의로 세상을 더 아름답게 꿈꾸는 사상가',
    (4,0):  '믿음직한 포용력과 중용의 덕으로 기둥 같은 역할을 하는 대인(大人)',
    (4,2):  '대범한 리더십과 도전 정신으로 새로운 영역을 개척하는 선봉장',
    (4,4):  '산처럼 묵직한 저력과 고집으로 끝내 해내는 불굴의 의지형',
    (4,6):  '열정적 리더십과 직선적 실행력으로 집단을 이끄는 에너지 넘치는 지도자',
    (4,8):  '실용적 분석력과 뛰어난 변화 적응력으로 환경을 이용하는 전략가',
    (4,10): '완고한 원칙과 인내로 오랜 시간에 걸쳐 큰 성취를 이루는 불굴형',
    (5,1):  '성실한 현실 감각과 인내로 탄탄한 재물 기반을 쌓는 최고의 관리자',
    (5,3):  '감성과 배려로 유연하게 인간관계를 엮어가는 조율의 달인',
    (5,5):  '집중력과 전략으로 현실적 목표를 착실하게 달성하는 실행가',
    (5,7):  '섬세한 포용력과 온화함으로 편안한 안정감을 주는 토대형 인물',
    (5,9):  '정밀함과 높은 자존감으로 완성도 있는 결과물을 만드는 장인',
    (5,11): '지혜로운 이상주의와 학문으로 깊이 있는 전문가를 지향하는 사색가',
    (6,0):  '날카로운 통찰력과 냉철함으로 전략을 설계하는 지혜로운 실행가',
    (6,2):  '거침없는 카리스마와 직선적 도전 정신으로 모든 장벽을 부수는 개척자',
    (6,4):  '든든한 저력과 전문성으로 두터운 신뢰를 쌓는 안정적 권위자',
    (6,6):  '폭발적 열정과 추진력으로 강렬하게 결과를 만드는 에너지 충만형',
    (6,8):  '냉철한 완벽주의와 강한 독립심으로 최고 수준을 고집하는 강인한 전문가',
    (6,10): '고독한 원칙주의로 한 분야의 깊은 전문성을 쌓아가는 권위자',
    (7,1):  '냉철한 섬세함과 인내로 원석을 다듬어 빛나는 보석을 만드는 장인',
    (7,3):  '탁월한 예술성과 감수성으로 유연하게 세상을 아름답게 표현하는 감각파',
    (7,5):  '전략적 날카로움과 집중력으로 조용하지만 강하게 성과를 내는 숨은 강자',
    (7,7):  '온화한 감성과 깊은 배려로 사람의 마음을 자연스럽게 끌어당기는 자석형',
    (7,9):  '극도로 정밀한 완벽주의와 강한 자존심으로 타협 없는 최고를 추구하는 보석형',
    (7,11): '낭만적 지혜와 예술성으로 깊은 전문성과 감성을 겸비한 예술가형 전문가',
    (8,0):  '깊은 통찰력과 유연성으로 세상의 흐름을 읽어내는 물의 지혜자',
    (8,2):  '왕성한 활동력과 다재다능함으로 끊임없이 새로운 도전을 즐기는 탐험가',
    (8,4):  '거대한 포용력과 숨겨진 저력으로 다양성을 품는 큰 물의 에너지',
    (8,6):  '수화(水火)의 역동적 충돌로 강렬하고 다이나믹한 삶의 에너지를 뿜는 인물',
    (8,8):  '지혜로운 분석력과 뛰어난 변화 적응력으로 어떤 환경에서도 길을 찾는 전략가',
    (8,10): '원칙과 깊이로 고집스럽게 전문성을 추구하는 묵직한 수행자',
    (9,1):  '꼼꼼한 인내와 뛰어난 현실 감각으로 재물을 착실히 쌓는 관리형',
    (9,3):  '풍부한 감성과 창의력으로 유연하게 세상과 소통하는 예술가형',
    (9,5):  '신비로운 집중력과 전략적 사고로 깊은 잠재력을 발휘하는 숨은 실력자',
    (9,7):  '높은 감성 지능과 온화한 배려로 사람들의 마음을 따뜻하게 안내하는 인물',
    (9,9):  '극도로 섬세한 완벽주의와 정밀함으로 최고 수준의 결과물을 만드는 장인',
    (9,11): '깊은 이상주의와 지혜로 내면의 세계를 탐구하는 현자(賢者)',
}

# 60甲子 연애·관계 패턴
_ILJU_RELATION = {
    (0,0):  '이성에게 진지하고 신중하게 다가가지만 상대가 먼저 마음을 열기를 기다리는 편이에요. 지식과 가치관이 맞는 파트너와 깊이 있는 관계를 만들어가요.',
    (0,2):  '솔직하고 당당한 매력으로 상대를 끌어당기지만 관계에서도 독립성을 중요하게 여겨요. 나의 공간을 존중해주는 파트너와 가장 잘 맞아요.',
    (0,4):  '겉은 든든하고 믿음직하지만 내면에는 깊은 감성과 이상이 있어요. 안정감을 주면서도 함께 성장해줄 수 있는 파트너에게 마음을 열어요.',
    (0,6):  '열정적이고 솔직한 표현으로 관계를 이끄는 편이에요. 같은 열정과 에너지를 가진 파트너와 함께할 때 시너지가 폭발해요.',
    (0,8):  '냉철하고 이성적인 외모 뒤에 깊은 감수성이 숨어 있어요. 지적이고 대화가 통하는 파트너와 점차 신뢰를 쌓아가는 방식을 선호해요.',
    (0,10): '원칙을 중요하게 여기는 성향이 강해 처음에는 거리감이 느껴질 수 있지만, 신뢰가 쌓이면 깊고 진한 관계를 유지해요. 가치관이 일치하는 사람과 오래가요.',
    (1,1):  '겉으로는 조용하고 차분하지만 관계에서 강한 내면의 고집이 있어요. 자신의 리듬을 존중해주는 파트너와 오랜 시간 신뢰를 쌓아가요.',
    (1,3):  '감성이 풍부하고 공감 능력이 뛰어나 자연스럽게 사람을 끌어당겨요. 창의적이고 감성적인 파트너와 특히 교류가 잘 맞아요.',
    (1,5):  '신비로운 매력과 전략적인 면이 공존해 처음에는 파악하기 어려운 인상을 줘요. 깊이 있고 지적인 파트너와 단계적으로 신뢰를 쌓는 방식을 선호해요.',
    (1,7):  '따뜻하고 배려 깊은 성향으로 자연스럽게 사람들의 마음을 끌어요. 정서적으로 안정된 파트너와 함께할 때 가장 편안하고 행복해요.',
    (1,9):  '완벽주의적 성향이 관계에도 적용되어 기준이 높은 편이에요. 섬세함과 세련됨을 이해해줄 수 있는 파트너와 깊은 관계를 맺어요.',
    (1,11): '이상주의적이고 낭만적인 성향으로 깊고 의미 있는 관계를 추구해요. 감성과 지성을 함께 갖춘 파트너와 철학적인 교류를 즐겨요.',
    (2,0):  '뜨거운 외면 뒤에 의외로 깊고 내성적인 감수성이 있어요. 진지하고 신뢰할 수 있는 파트너와 안정적인 관계를 이루면 오래가요.',
    (2,2):  '열정적이고 활기 넘치는 에너지로 자연스럽게 사람들의 중심이 돼요. 비슷한 에너지와 목표를 가진 파트너와 함께 앞으로 전진하는 관계를 원해요.',
    (2,4):  '다재다능하고 포용적인 성향으로 다양한 사람들과 잘 어울려요. 안정감과 개방성을 동시에 갖춘 파트너와 함께 풍요로운 관계를 만들어요.',
    (2,6):  '강렬한 에너지와 솔직함이 관계에서도 그대로 드러나요. 뜨거운 열정을 받아줄 수 있는 강한 파트너가 필요해요. 감정 기복을 조절하는 것이 좋은 관계의 열쇠예요.',
    (2,8):  '냉철함과 분석적인 면이 관계에서도 드러나 처음에는 거리감이 있어 보여요. 지적이고 실용적인 파트너와 점차 신뢰를 쌓아 깊은 관계로 발전해요.',
    (2,10): '원칙과 고집이 관계에서도 드러나 처음에는 까다롭게 느껴질 수 있어요. 자신의 기준에 맞는 파트너와 깊은 신뢰를 쌓으면 매우 헌신적인 관계를 만들어요.',
    (3,1):  '섬세하고 신중한 성향으로 쉽게 마음을 열지 않지만, 한번 신뢰하면 매우 헌신적이에요. 현실적이고 꾸준한 파트너와 안정적인 관계를 만들어가요.',
    (3,3):  '따뜻한 감수성과 창의성으로 자연스럽게 사람들의 마음을 열어요. 예술적·감성적 감각을 공유할 수 있는 파트너와 깊은 교류를 즐겨요.',
    (3,5):  '집중력과 욕망이 관계에서도 드러나 원하는 파트너에게 강하게 집착하는 경향이 있어요. 상대방의 독립성을 존중하는 법을 배우면 더 건강한 관계가 돼요.',
    (3,7):  '따뜻한 감성 지능으로 사람들의 마음을 자연스럽게 이해하고 배려해요. 정서적으로 교감할 수 있는 파트너와 진심 어린 관계를 만들어요.',
    (3,9):  '완벽주의적이고 세련된 기준이 관계에서도 높아 쉽게 만족하지 않아요. 자신만의 기준과 감각을 공유할 수 있는 파트너와 깊은 관계를 맺어요.',
    (3,11): '지혜롭고 낭만적인 성향으로 깊은 이야기를 나눌 수 있는 파트너를 원해요. 정신적 교감이 강한 관계에서 행복을 느껴요.',
    (4,0):  '든든한 외면과 달리 내면에는 지적 감수성이 있어요. 안정감을 주면서도 지적 교류가 가능한 파트너와 함께 균형 잡힌 관계를 만들어요.',
    (4,2):  '대범하고 포용적이어서 다양한 사람들과 잘 어울려요. 리더십 있고 활동적인 파트너와 함께 큰 목표를 향해 나아가는 관계를 원해요.',
    (4,4):  '묵직하고 고집스러운 성향이 관계에서도 드러나요. 안정적이고 신뢰할 수 있는 파트너와 장기적인 관계를 선호하며, 변화보다는 지속성을 중시해요.',
    (4,6):  '열정적이고 직선적인 성향으로 관계에서도 솔직하게 감정을 표현해요. 비슷한 에너지와 목표를 공유하는 파트너와 활발한 관계를 만들어가요.',
    (4,8):  '실용적이고 분석적인 성향으로 관계를 현실적으로 바라봐요. 실용적이고 합리적인 파트너와 함께 구체적인 계획을 세우는 관계가 잘 맞아요.',
    (4,10): '원칙이 강하고 완고한 성향이 관계에서도 드러나요. 자신의 가치관을 존중해주는 파트너와 신뢰를 쌓으면 매우 헌신적이고 든든한 관계가 돼요.',
    (5,1):  '성실하고 현실적인 성향으로 관계에서도 믿음직한 모습을 보여요. 안정적이고 꾸준한 파트너와 오랜 시간 신뢰를 쌓아가는 관계가 잘 맞아요.',
    (5,3):  '따뜻하고 배려 깊은 성향으로 관계에서 감성적인 연결을 중요하게 여겨요. 창의적이고 감성이 풍부한 파트너와 교류가 풍요로워요.',
    (5,5):  '집중력이 강하고 전략적인 성향이 관계에서도 목적의식으로 나타나요. 비슷한 목표 의식과 실행력을 가진 파트너와 함께 성장하는 관계를 원해요.',
    (5,7):  '섬세하고 온화한 성향으로 사람들과 자연스럽게 어울려요. 포용력 있고 안정적인 파트너와 함께 따뜻한 관계를 오랫동안 유지해요.',
    (5,9):  '자존감이 강하고 정밀한 성향이 관계에서도 높은 기준으로 나타나요. 세련되고 전문성 있는 파트너와 깊은 교류를 나눠요.',
    (5,11): '이상주의적이고 지적인 성향으로 깊이 있는 대화와 철학적 교류를 즐겨요. 학문적이고 사려 깊은 파트너와 오랜 시간 함께 성장해요.',
    (6,0):  '냉철하고 전략적인 외면 뒤에 날카로운 통찰력이 있어요. 지적이고 실력 있는 파트너와 공통의 목표를 향해 함께 나아가는 관계를 원해요.',
    (6,2):  '카리스마와 직선적인 에너지로 관계에서도 강하게 존재감을 드러내요. 자신의 강한 성향을 감당할 수 있는 파트너와 함께해야 균형이 맞아요.',
    (6,4):  '포용력 있고 든든한 성향이 관계에서도 신뢰를 만들어요. 안정적이고 실력 있는 파트너와 함께 탄탄한 기반을 쌓아가는 관계를 원해요.',
    (6,6):  '강렬한 충동과 열정이 관계에서도 뜨겁게 드러나요. 역동적인 파트너와 함께하면 시너지가 나지만, 지속성을 위해 안정감도 필요해요.',
    (6,8):  '완벽주의적이고 독립적인 성향이 강해 관계에서도 자신의 기준을 잘 굽히지 않아요. 독립성을 존중해주는 파트너와 함께할 때 가장 잘 맞아요.',
    (6,10): '원칙주의적이고 고독한 성향이 관계에서도 드러나 쉽게 마음을 열지 않아요. 자신의 세계를 이해하고 존중해주는 파트너와 깊은 신뢰 관계를 형성해요.',
    (7,1):  '섬세하고 냉철한 성향이 관계에서도 쉽게 마음을 열지 않는 것으로 나타나요. 인내심 있고 안정적인 파트너와 천천히 신뢰를 쌓아가면 깊은 관계가 돼요.',
    (7,3):  '예술적 감수성과 유연한 적응력으로 다양한 사람들과 자연스럽게 교류해요. 창의적이고 감성이 풍부한 파트너와 특히 깊은 공감대가 형성돼요.',
    (7,5):  '전략적이고 날카로운 성향이 관계에서도 냉철한 판단으로 나타나요. 실력 있고 신뢰할 수 있는 파트너와 합리적인 관계를 구축해요.',
    (7,7):  '온화하고 감성적인 성향으로 주변 사람들을 자연스럽게 배려해요. 따뜻하고 사려 깊은 파트너와 안정적이고 행복한 관계를 이뤄요.',
    (7,9):  '완벽주의와 높은 자존심이 관계에서도 타협하지 않는 기준으로 나타나요. 자신의 가치를 인정해주는 파트너와 함께할 때 가장 만족스러운 관계가 돼요.',
    (7,11): '낭만적이고 지적인 성향으로 깊이 있는 대화와 철학적 교류를 즐겨요. 지성과 감성을 갖춘 파트너와 예술적·학문적 교류가 풍요로운 관계를 원해요.',
    (8,0):  '지혜롭고 통찰력 있는 성향으로 관계에서도 깊이 있는 교류를 원해요. 지적이고 감성적인 파트너와 철학적인 대화를 나누는 관계가 잘 맞아요.',
    (8,2):  '활동적이고 다재다능한 성향으로 다양한 사람들과 자연스럽게 어울려요. 비슷한 에너지와 호기심을 가진 파트너와 함께 새로운 경험을 탐색하는 관계를 원해요.',
    (8,4):  '포용력이 크고 다양성을 품는 성향으로 다양한 사람들을 자연스럽게 받아들여요. 깊이 있고 안정적인 파트너와 장기적이고 견고한 관계를 만들어요.',
    (8,6):  '강렬하고 역동적인 에너지가 관계에서도 활발하게 드러나요. 빠른 판단과 결정을 즐기지만 관계의 안정성을 위해 감정 기복을 조율하는 것이 중요해요.',
    (8,8):  '지혜롭고 분석적인 성향으로 관계를 전략적으로 접근하는 경향이 있어요. 지적이고 실용적인 파트너와 함께 목표를 공유하며 발전하는 관계를 원해요.',
    (8,10): '원칙적이고 깊이 있는 성향이 관계에서도 신뢰와 무게감으로 나타나요. 자신의 원칙을 이해하고 존중해주는 파트너와 오래가는 관계를 형성해요.',
    (9,1):  '꼼꼼하고 인내심 있는 성향으로 관계에서도 신뢰를 가장 중요하게 여겨요. 안정적이고 현실적인 파트너와 함께 오래가는 관계를 만들어가요.',
    (9,3):  '감성적이고 창의적인 성향으로 다양한 사람들과 자연스럽게 공감대를 형성해요. 예술적이고 감성이 풍부한 파트너와 깊은 교류를 즐겨요.',
    (9,5):  '집중력이 강하고 신비로운 매력이 있어 처음에는 파악하기 어렵지만, 깊이 사귀면 강한 유대감이 형성돼요. 지적이고 목표 의식 있는 파트너와 함께 성장하는 관계를 원해요.',
    (9,7):  '높은 감성 지능과 따뜻한 배려로 자연스럽게 사람들의 마음을 이끌어요. 감성적이고 사려 깊은 파트너와 서로를 잘 이해하는 관계를 만들어요.',
    (9,9):  '섬세하고 완벽주의적인 성향이 관계에서도 높은 기준과 정밀함으로 나타나요. 전문성과 세련됨을 갖춘 파트너와 깊은 교류를 나눠요.',
    (9,11): '깊은 이상주의와 내면 지향적 성향으로 관계에서도 철학적이고 깊이 있는 교류를 원해요. 지혜롭고 내면이 깊은 파트너와 정신적으로 연결되는 관계가 가장 행복해요.',
}

# 60甲子 삶의 방향·조언
_ILJU_HINT = {
    (0,0):  '지적 탐구와 행동력이 결합된 이 일주는 새로운 분야를 개척하는 데 강점이 있어요. 한 가지에 집중하면 누구도 따라오기 어려운 전문가가 될 수 있어요.',
    (0,2):  '개척정신과 리더십이 강점인 이 일주는 자신만의 길을 걸어가는 선구자 스타일이에요. 남의 시선보다 자신의 신념을 따를 때 가장 빛나요.',
    (0,4):  '전문성과 포용력이 결합된 이 일주는 탄탄한 기반 위에서 큰 성과를 만들어요. 서두르지 않고 꾸준히 쌓아갈 때 장기적으로 강한 힘이 발휘돼요.',
    (0,6):  '표현력과 열정이 강점인 이 일주는 많은 사람들에게 영감을 줄 수 있어요. 에너지를 지속 가능하게 관리하면서 사람과 연결될 때 가장 큰 임팩트를 만들어요.',
    (0,8):  '날카로운 분석력과 강한 의지가 결합된 이 일주는 어려운 환경에서 오히려 진가를 발휘해요. 경쟁이 있는 분야에서 도전할수록 더 강해지는 스타일이에요.',
    (0,10): '고집과 원칙이 결합된 이 일주는 한 분야를 오래 파고들었을 때 독보적인 전문가가 돼요. 유연함을 조금 더 수용하면 훨씬 많은 문이 열려요.',
    (1,1):  '어떤 환경에서도 살아남는 강한 생명력이 이 일주의 최대 강점이에요. 인내와 꾸준함으로 서서히 쌓아가면 남들이 놀랄 만한 성과를 만들어내요.',
    (1,3):  '창의성과 감수성이 강점인 이 일주는 예술·교육·콘텐츠처럼 감성이 가치가 되는 분야에서 특히 빛나요. 자신의 감성을 신뢰하는 것이 가장 중요해요.',
    (1,5):  '집중력과 전략적 사고가 결합된 이 일주는 목표를 향해 조용하지만 강하게 전진하는 스타일이에요. 드러내지 않고 쌓아가는 힘이 결국 큰 성과로 이어져요.',
    (1,7):  '따뜻한 감성과 섬세한 배려가 강점인 이 일주는 사람을 돌보고 연결하는 역할에서 탁월해요. 자신도 충분히 보살핌을 받는 것이 중요해요.',
    (1,9):  '정밀함과 완성도 추구가 이 일주의 핵심 강점이에요. 기술·예술·금융처럼 전문성이 요구되는 분야에서 기준을 높게 유지할수록 더 높은 가치를 인정받아요.',
    (1,11): '지적 감성과 이상주의가 결합된 이 일주는 의미와 깊이를 추구하는 분야에서 독보적인 위치를 만들어요. 이상을 현실과 연결하는 능력을 키우면 빛을 발해요.',
    (2,0):  '열정과 지혜가 결합된 이 일주는 사람들을 이끌면서도 깊이 있게 사고하는 능력이 있어요. 표면의 에너지와 내면의 통찰을 함께 활용하면 남다른 성과를 만들어요.',
    (2,2):  '리더십과 추진력이 넘치는 이 일주는 가만히 있는 것보다 도전하고 실행할 때 가장 강해요. 자신의 에너지를 지속 가능한 방향으로 관리하는 것이 장기 성공의 열쇠예요.',
    (2,4):  '다방면의 재능과 포용력이 강점인 이 일주는 여러 분야를 연결하는 역할에서 특히 뛰어나요. 다양성을 강점으로 활용할수록 더 많은 기회가 열려요.',
    (2,6):  '강렬한 열정과 추진력이 이 일주의 최대 강점이에요. 소진되지 않도록 에너지를 전략적으로 분배하는 것이 장기적인 성공에 중요해요.',
    (2,8):  '분석력과 변화 적응력이 결합된 이 일주는 빠르게 변화하는 환경에서 기회를 찾는 능력이 탁월해요. IT·금융·분석직에서 강한 경쟁력을 발휘해요.',
    (2,10): '전문성과 원칙에 기반한 이 일주는 한 분야를 오래 파고들수록 빛을 발해요. 법률·종교·연구처럼 깊이가 필요한 분야에서 탁월한 권위자가 될 수 있어요.',
    (3,1):  '인내와 섬세함이 결합된 이 일주는 꾸준히 쌓아가는 힘이 강해요. 빠른 성과를 쫓기보다 한 걸음씩 확실하게 나아갈 때 가장 견고한 결과가 나와요.',
    (3,3):  '감수성과 창의성이 강점인 이 일주는 예술·교육·상담처럼 사람의 마음을 움직이는 분야에서 탁월한 능력을 발휘해요. 자신의 감성을 충분히 표현할 환경이 중요해요.',
    (3,5):  '강한 집중력과 비즈니스 감각이 결합된 이 일주는 목표를 향해 전력질주하는 능력이 있어요. 에너지를 지속적으로 관리하면서 분산하지 않을 때 최고의 성과가 나와요.',
    (3,7):  '감성 지능과 예술성이 강점인 이 일주는 사람을 연결하고 돌보는 역할에서 빛나요. 자신의 따뜻함을 지치지 않게 유지하는 것이 삶의 중요한 과제예요.',
    (3,9):  '정밀함과 예술적 완성도가 강점인 이 일주는 기술·예술·의료처럼 완성도가 가치인 분야에서 최고를 추구해요. 자신의 기준을 유지하면서도 유연성을 키우는 것이 중요해요.',
    (3,11): '지혜와 이상주의가 결합된 이 일주는 깊이 있는 전문성을 쌓는 분야에서 오래 빛나요. 현실과 이상의 균형을 찾는 것이 삶의 핵심 과제예요.',
    (4,0):  '포용력과 지적 통찰이 결합된 이 일주는 다양한 사람들을 품으면서도 전략적으로 사고하는 능력이 있어요. 안정과 혁신의 균형을 잡는 것이 삶의 핵심이에요.',
    (4,2):  '대범한 리더십과 행동력이 강점인 이 일주는 큰 그림을 그리고 실행하는 역할에서 뛰어나요. 세밀한 부분도 놓치지 않는 습관을 기르면 완성도가 더욱 높아져요.',
    (4,4):  '강한 저력과 인내가 이 일주의 핵심 강점이에요. 부동산·건설·토지처럼 실물 기반의 분야에서 장기 보유 전략을 유지하면 큰 자산을 만들어요.',
    (4,6):  '리더십과 열정이 결합된 이 일주는 에너지 기반의 활동적인 분야에서 강한 성과를 만들어요. 씀씀이가 클 수 있으니 수입과 지출의 균형을 잡는 것이 중요해요.',
    (4,8):  '실용성과 변화 적응력이 강점인 이 일주는 빠른 환경 변화 속에서 기회를 포착하는 능력이 탁월해요. IT·물류·금융 분야에서 행동력을 발휘하면 성과가 커요.',
    (4,10): '원칙과 인내가 결합된 이 일주는 오랜 시간 쌓아온 것이 가장 강한 자산이에요. 법조·연구·부동산처럼 깊이와 신뢰가 필요한 분야에서 탁월해요.',
    (5,1):  '성실함과 현실 감각이 강점인 이 일주는 꾸준히 관리하고 쌓아가는 능력이 탁월해요. 재물 관리와 부동산 분야에서 특히 강한 경쟁력이 나와요.',
    (5,3):  '감성과 유연성이 결합된 이 일주는 사람과 사람을 연결하고 돌보는 역할에서 빛나요. 서비스·교육·예술 분야에서 관계 기반의 수입이 자연스럽게 만들어져요.',
    (5,5):  '목표 지향적인 집중력과 전략적 사고가 이 일주의 핵심 강점이에요. 금융·사업·전략 기획 분야에서 명확한 목표를 향해 집중할수록 큰 성과가 나와요.',
    (5,7):  '온화함과 섬세함이 결합된 이 일주는 음식·복지·상담처럼 사람의 삶에 밀착되는 분야에서 꾸준히 빛나요. 안정적인 기반을 먼저 확보하고 성장하는 방식이 맞아요.',
    (5,9):  '정밀함과 자존감이 강점인 이 일주는 기술·품질 기반 분야에서 완성도 높은 결과물로 프리미엄 수익을 만들어요. 기준을 유지하면서 실행력을 더하면 최고가 돼요.',
    (5,11): '지혜와 학문적 깊이가 강점인 이 일주는 전문 지식을 활용하는 분야에서 독보적인 위치를 만들어요. 지식을 현실로 연결하는 실행력을 키우면 훨씬 더 빛나요.',
    (6,0):  '지혜와 실행력이 결합된 이 일주는 금융·IT·전략 분야에서 지식과 행동의 시너지로 큰 성과를 만들어요. 분석하고 실행하는 사이클을 빠르게 돌릴수록 앞서가요.',
    (6,2):  '강렬한 추진력과 도전 정신이 이 일주의 최대 강점이에요. 사업·무역·스포츠처럼 경쟁이 있는 분야에서 거침없이 도전할수록 더 강해져요.',
    (6,4):  '저력과 전문성이 결합된 이 일주는 탄탄한 기반 위에서 꾸준히 쌓아가는 방식이 맞아요. 부동산·기술·법조 분야에서 오래 파고들수록 강한 자산이 만들어져요.',
    (6,6):  '폭발적인 에너지와 추진력이 강점이지만 충동적인 결정을 조심해야 해요. 에너지를 전략적으로 관리하고 장기적인 시각을 유지할 때 최고의 성과가 나와요.',
    (6,8):  '냉철한 완벽주의가 이 일주의 핵심 강점이에요. 기술·의료·금융 분야에서 높은 기준을 유지하면 고수익과 명성이 자연스럽게 따라와요.',
    (6,10): '깊은 전문성과 원칙이 결합된 이 일주는 한 분야를 오래 파고들수록 독보적인 권위자가 돼요. 유연성을 조금 더 허용하면 더 많은 기회가 찾아와요.',
    (7,1):  '인내와 섬세함이 결합된 이 일주는 보석·미용·정밀 기술처럼 섬세함이 가치가 되는 분야에서 탁월해요. 꾸준히 쌓아가는 과정을 즐길 때 가장 빛나요.',
    (7,3):  '예술성과 감각이 결합된 이 일주는 패션·콘텐츠·예술처럼 감각이 돈이 되는 분야에서 특히 강해요. 자신의 미적 감각을 믿고 표현하면 독보적인 브랜드가 돼요.',
    (7,5):  '전략적 사고와 날카로운 판단력이 이 일주의 핵심 강점이에요. 금융·법률·전략 분야에서 조용하지만 강한 실행력으로 큰 성과를 만들어요.',
    (7,7):  '온화함과 배려가 강점인 이 일주는 서비스·예술·상담처럼 사람의 마음을 다루는 분야에서 탁월해요. 자신의 따뜻한 에너지를 지속 가능하게 유지하는 것이 중요해요.',
    (7,9):  '정밀함과 완벽주의가 이 일주의 최대 강점이에요. 기술·의료·보석처럼 완성도가 최고 가치인 분야에서 타협 없는 기준을 유지하면 독보적인 전문가가 돼요.',
    (7,11): '지혜와 예술성이 결합된 이 일주는 학문·예술·상담처럼 전문성과 감성이 함께 필요한 분야에서 독보적인 위치를 만들어요. 내면의 예리함을 믿고 표현하세요.',
    (8,0):  '지혜와 통찰이 극대화된 이 일주는 정보·금융·전략 분야에서 흐름을 읽는 능력이 최고예요. 내면의 통찰을 실행으로 연결하는 것이 가장 중요한 과제예요.',
    (8,2):  '활동력과 다재다능함이 강점인 이 일주는 무역·사업·IT처럼 활발하게 움직일수록 수입이 늘어나는 분야가 잘 맞아요. 다양한 경험이 최고의 자산이에요.',
    (8,4):  '포용력과 저력이 강점인 이 일주는 부동산·금융·법조처럼 내부에 쌓인 자원이 가치가 되는 분야에서 강해요. 넓게 품으면서도 중심을 잃지 않는 것이 핵심이에요.',
    (8,6):  '역동적인 에너지와 행동력이 이 일주의 핵심 강점이에요. 재물 흐름이 빠른 분야에서 활발하게 움직이되, 수입과 지출의 균형을 잡는 습관이 필요해요.',
    (8,8):  '지혜와 변화 적응력이 결합된 이 일주는 IT·금융·전략처럼 변화가 빠른 분야에서 기회를 빠르게 포착해요. 분석하고 실행하는 싸이클을 반복할수록 앞서가요.',
    (8,10): '원칙과 깊이가 결합된 이 일주는 장기적으로 전문성을 쌓아가는 방식이 맞아요. 법조·연구·전문직에서 오래 쌓은 것이 노년까지 강한 자산이 돼요.',
    (9,1):  '인내와 현실 감각이 강점인 이 일주는 꾸준한 관리와 저축으로 안정적인 자산을 쌓아요. 부동산·금융처럼 장기 보유가 강점인 분야가 잘 맞아요.',
    (9,3):  '감성과 창의성이 강점인 이 일주는 예술·콘텐츠·교육처럼 감성이 가치가 되는 분야에서 빛을 발해요. 자신의 감성을 출구로 표현할수록 행복과 성과가 함께 와요.',
    (9,5):  '집중력과 신비로운 전략 사고가 이 일주의 강점이에요. 금융·기획·전략 분야에서 드러내지 않고 조용히 쌓아가는 방식으로 최고의 성과를 만들어요.',
    (9,7):  '감성 지능과 온화함이 강점인 이 일주는 상담·서비스·복지처럼 사람의 마음을 다루는 분야에서 탁월해요. 자신의 에너지를 소진하지 않도록 경계를 세우는 것이 중요해요.',
    (9,9):  '섬세함과 완벽주의가 결합된 이 일주는 정밀 기술·금융·의료처럼 완성도가 최고 가치인 분야에서 강해요. 완성도 높은 결과물이 최고의 경쟁력이에요.',
    (9,11): '깊은 지혜와 이상주의가 결합된 이 일주는 학문·철학·상담·예술처럼 깊이가 있는 분야에서 독보적인 전문가가 돼요. 내면의 세계를 충분히 탐구하고 표현하는 삶을 사세요.',
}

_UNS_ICON = {
    '장생':'🌱','목욕':'✨','관대':'🎓','건록':'💼','제왕':'👑',
    '쇠':'🍃','병':'🌙','사':'🕊','묘':'🌿','절':'🌊','태':'🌸','양':'🌼',
}
_UNS_SHORT = {
    '장생':'성장·시작','목욕':'감성·매력','관대':'패기·도전','건록':'자립·전문',
    '제왕':'절정·카리스마','쇠':'성숙·안정','병':'감수성·깊이','사':'변화·전환',
    '묘':'숙성·집중','절':'비움·재시작','태':'잉태·가능성','양':'양육·준비',
}

def _render_ilju_card(name, pillars, no_time=False):
    from saju import _ilju_text, UNSUNG_DESC, get_12unsung
    ilgan = pillars[2][0]
    ilji  = pillars[2][1]
    ilju_name = CHEONGAN[ilgan] + JIJI[ilji]
    extra = _ILJU_EXTRA.get((ilgan, ilji), {})
    _core  = _ILJU_CORE.get((ilgan, ilji), '')
    base_text = _ilju_text(ilgan, ilji)
    kw_html = ''
    for kw in extra.get('kw', []):
        kw_html += (
            f'<span style="background:#ede9fe;color:#6d28d9;font-size:0.78rem;'
            f'font-weight:700;border-radius:20px;padding:3px 10px;margin:2px 3px;'
            f'display:inline-block;">#{kw}</span>'
        )
    st.markdown(
        f'<div style="font-size:1.05rem;font-weight:800;color:#374151;margin-bottom:6px;">'  
        f'\U0001f4d6 {ilju_name}\uc77c\uc8fc \u2014 {name}\ub2d8\uc758 \ud0c0\uace0\ub09c \ubcf8\uc9c8</div>'
        f'<div style="margin-bottom:8px;">{kw_html}</div>',
        unsafe_allow_html=True,
    )
    if _core:
        st.markdown(
            f'<div style="background:#f5f3ff;border-left:3px solid #8b5cf6;'
            f'border-radius:0 8px 8px 0;padding:8px 14px;margin-bottom:10px;">'
            f'<span style="font-size:0.88rem;font-weight:700;color:#5b21b6;">{_core}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )
    health = extra.get('health', '')
    wealth = extra.get('wealth', '')
    if health or wealth:
        col_a, col_b = st.columns(2)
        if health:
            col_a.markdown(
                f'<div style="background:#fef2f2;border:1px solid #fecaca;border-radius:10px;'
                f'padding:10px 14px;">'
                f'<div style="font-size:0.72rem;font-weight:700;color:#dc2626;margin-bottom:4px;">\U0001f33f \uac74\uac15 \ucde8\uc57d \ubd80\uc704</div>'
                f'<div style="font-size:0.85rem;color:#374151;">{health}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        if wealth:
            col_b.markdown(
                f'<div style="background:#f0fdf4;border:1px solid #bbf7d0;border-radius:10px;'
                f'padding:10px 14px;">'
                f'<div style="font-size:0.72rem;font-weight:700;color:#16a34a;margin-bottom:4px;">\U0001f4b0 \uc7ac\ubb3c \ud328\ud134</div>'
                f'<div style="font-size:0.85rem;color:#374151;">{wealth}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
    _rel_txt  = _ILJU_RELATION.get((ilgan, ilji), '')
    _hint_txt = _ILJU_HINT.get((ilgan, ilji), '')
    if _rel_txt or _hint_txt:
        _r_inner = ''
        if _rel_txt:
            _r_inner += (
                f'<div style="font-size:0.72rem;color:#9ca3af;font-weight:600;margin-bottom:4px;">💑 연애·관계 패턴</div>'
                f'<div style="font-size:0.82rem;color:#831843;line-height:1.65;margin-bottom:{"8px" if _hint_txt else "0"};">{_rel_txt}</div>'
            )
        if _hint_txt:
            _sep2 = '<div style="border-top:1px solid #fbcfe8;margin:0 0 8px;"></div>' if _rel_txt else ''
            _r_inner += (
                f'{_sep2}'
                f'<div style="font-size:0.72rem;color:#9ca3af;font-weight:600;margin-bottom:4px;">🌟 삶의 방향 조언</div>'
                f'<div style="font-size:0.82rem;color:#831843;line-height:1.65;">{_hint_txt}</div>'
            )
        st.markdown(
            f'<div style="background:linear-gradient(135deg,#fdf2f8,#fce7f3);'
            f'border:1px solid #fbcfe8;border-radius:10px;padding:11px 14px;margin-top:10px;">'
            f'{_r_inner}</div>',
            unsafe_allow_html=True,
        )
    # ── 십이운성(十二運星) ──────────────────────────────────────────
    st.markdown('---')
    st.markdown('**🌙 십이운성(十二運星) — 각 주의 에너지 단계**')
    _order  = [0, 1, 2] if no_time else [0, 1, 2, 3]
    _labels = ['년주', '월주', '일주'] if no_time else ['년주', '월주', '일주', '시주']
    _cols   = st.columns(len(_order))
    for col, idx, lbl in zip(_cols, _order, _labels):
        _g, _j = pillars[idx]
        _uns = get_12unsung(ilgan, _j)
        _icon  = _UNS_ICON.get(_uns, '')
        _short = _UNS_SHORT.get(_uns, _uns)
        _is_il = (idx == 2)
        _bg    = 'linear-gradient(135deg,#fdf4ff,#ede9fe)' if _is_il else '#f8fafc'
        _bdr   = '2px solid #c4b5fd' if _is_il else '1px solid #e2e8f0'
        col.markdown(
            f'<div style="background:{_bg};border:{_bdr};border-radius:10px;'
            f'padding:10px 6px;text-align:center;">'
            f'<div style="font-size:0.72rem;color:#6b7280;font-weight:600;margin-bottom:2px;">{lbl}</div>'
            f'<div style="font-size:1.3rem;line-height:1.2;">{_icon}</div>'
            f'<div style="font-size:0.9rem;font-weight:800;color:#374151;">{_uns}</div>'
            f'<div style="font-size:0.75rem;color:#6b7280;margin-top:1px;">{_short}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    st.markdown('')
    il_uns = get_12unsung(ilgan, ilji)
    il_desc = UNSUNG_DESC.get(il_uns, '')
    if il_desc:
        st.markdown(f'**일주 {_UNS_ICON.get(il_uns,"")} {il_uns} — 상세**')
        st.markdown(il_desc)
    # ────────────────────────────────────────────────────────────
    st.markdown('')
    if base_text:
        st.markdown(base_text)


def _render_thisyear_section(name, pillars, birth_year, card_id="main", rel_status='솔로', daeun=None):
    cur = datetime.now(_KST).year
    if daeun:
        dae_start = min(yr for _, yr, _, _ in daeun)
        dae_end   = max(yr for _, yr, _, _ in daeun) + 9
        year_range = list(range(min(dae_start, cur - 3), max(dae_end, cur + 8) + 1))
    else:
        year_range = list(range(cur - 3, cur + 8))
    safe_name = name.replace(" ", "_")
    sel_key = f"thisyear_{safe_name}_{card_id}"
    sel_year = st.select_slider(
        "연도 선택",
        options=year_range,
        value=cur,
        key=sel_key,
    )
    result_text = analyze_this_year(name, pillars, birth_year, sel_year, rel_status)
    if daeun:
        _combo = _daeun_sewoon_combo(pillars, daeun, sel_year)
        if _combo:
            st.markdown(_md(_combo))
    st.markdown(_md(result_text))

    share_key = f"share_{safe_name}_{card_id}_{sel_year}"
    if st.button("📋 결과 텍스트 복사", key=share_key, width="content"):
        st.session_state[f"{share_key}_show"] = True
    if st.session_state.get(f"{share_key}_show"):
        st.text_area("아래 전체 선택 후 복사하세요", value=result_text,
                     height=200, key=f"{share_key}_area", label_visibility="collapsed")


# 신강/신약(True/False) × 용신오행 활동 조언 (2×5=10)
_STRENGTH_YONG_COMMENT = {
    (True, '목'): '일간의 힘이 왕성한 당신에게 木 기운은 그 에너지를 창의와 성장으로 흘려보내는 통로예요. 규칙적인 운동·산책·목공예처럼 몸을 쓰는 활동으로 기운을 건강하게 발산하세요.',
    (True, '화'): '일간이 강한 당신에게 火 기운은 풍부한 에너지를 열정으로 표현하는 출구예요. 사람을 만나고 발표하고 가르치는 활동으로 적극적으로 기운을 쏟아내세요.',
    (True, '토'): '강한 일간 에너지를 土 기운으로 흘려보내면 현실적인 성과로 연결돼요. 계획을 실행에 옮기고 경제활동을 통해 활력을 재물로 전환하세요.',
    (True, '금'): '일간의 힘이 강할 때 金 기운은 그 에너지를 다듬고 방향을 잡아주는 역할을 해요. 원칙 있는 루틴과 규율 있는 생활로 에너지를 체계적으로 관리하세요.',
    (True, '수'): '일간이 강한 당신이 水 기운을 용신으로 삼으면 학습과 사색으로 에너지를 정화해요. 독서·명상·수영처럼 내면을 채우는 활동이 오히려 균형을 잡아줘요.',
    (False,'목'): '일간의 힘이 약할 때 木 기운은 뿌리를 내리게 해주는 토대예요. 숲 산책·요가·가벼운 스트레칭으로 천천히 에너지를 채우는 활동이 효과적이에요.',
    (False,'화'): '일간이 약한 당신에게 火 기운은 활력을 불어넣는 따뜻한 에너지예요. 햇빛 아래 활동하기·캠핑·긍정적인 사람들과의 만남이 일간을 강화해줘요.',
    (False,'토'): '신약한 당신에게 土 기운은 불안정한 에너지를 잡아주는 단단한 기반이에요. 규칙적인 식사와 생활 리듬, 황토·도예·텃밭 활동이 안정감을 높여줘요.',
    (False,'금'): '일간이 약할 때 金 기운은 예리함과 자신감을 채워주는 원천이에요. 악기 연주·정밀 작업·격식 있는 자기관리 루틴이 내면의 힘을 키워줘요.',
    (False,'수'): '신약한 당신에게 水 기운은 조용히 힘을 보충해주는 깊은 샘이에요. 충분한 수면·수분 섭취·명상·바다나 강 여행으로 고요히 에너지를 회복하세요.',
}

# 格局 카테고리 매핑
_GYEOK_CAT_MAP = {
    '건록격':'비겁', '월겁격':'비겁', '종강격':'비겁',
    '식신격':'식상', '상관격':'식상', '종아격':'식상', '염상격(炎上格)':'식상',
    '편재격':'재성', '정재격':'재성', '종재격':'재성', '가색격(稼穡格)':'재성',
    '편관격':'관성', '정관격':'관성', '종살격':'관성', '종혁격(從革格)':'관성',
    '편인격':'인성', '정인격':'인성', '곡직격(曲直格)':'인성', '윤하격(潤下格)':'인성',
}

# 格局 카테고리 × 용신오행 직업 맞춤 코멘트 (5×5=25)
_GYEOK_YONG_JOB_COMMENT = {
    ('비겁','목'): '독립심이 강한 당신이 木 기운을 만나면 자기계발과 성장이 맞물려 시너지가 나요. 교육·기획·언론처럼 지식을 성장으로 연결하는 분야에서 경쟁력이 빛을 발해요.',
    ('비겁','화'): '추진력 강한 당신에게 火 기운은 표현과 소통의 날개예요. IT·마케팅·방송처럼 에너지를 드러내는 무대에서 존재감이 특히 강해요.',
    ('비겁','토'): '자기 주도적 성향에 土 기운이 더해지면 안정적인 기반 위에서 독립을 이뤄요. 건설·유통·부동산처럼 실물 경제 분야에서 탄탄한 입지가 생겨요.',
    ('비겁','금'): '강한 개성과 金 기운이 결합되면 규율과 원칙으로 성과를 만드는 구조예요. 금융·법률·경찰 계열에서 당신의 강함이 올바른 방향을 찾아요.',
    ('비겁','수'): '독립적인 성향과 水 기운이 어우러지면 전략과 통찰이 강점이 돼요. 연구·무역·철학처럼 깊은 사고가 필요한 분야에서 경쟁력이 생겨요.',
    ('식상','목'): '창의적인 당신이 木 기운을 용신으로 삼으면 재능이 지식으로 체계화돼요. 교육·강의·출판처럼 재능을 나누는 활동에서 보람과 성과가 동시에 와요.',
    ('식상','화'): '표현력이 뛰어난 당신에게 火 기운은 무대와 관중이에요. 방송·연예·마케팅처럼 사람들 앞에 서는 일에서 재능이 빛을 발해요.',
    ('식상','토'): '풍부한 재능에 土 안정감이 더해지면 현실적인 결실이 생겨요. 요식업·식품·콘텐츠처럼 사람의 일상에 밀착된 분야에서 꾸준한 성과를 만들어요.',
    ('식상','금'): '창의성과 金 기운이 결합되면 정밀하고 전문적인 작업에서 강해요. 디자인·공예·정밀기술처럼 섬세함과 기술이 맞닿은 분야가 잘 맞아요.',
    ('식상','수'): '재능과 水 기운이 만나면 깊이 있는 연구와 창작으로 이어져요. 철학·문학·R&D처럼 사색과 표현이 함께 필요한 분야에서 독보적인 영역을 만들어요.',
    ('재성','목'): '사업 감각과 木 기운이 어우러지면 교육·환경·기획 분야에서 수익 모델을 잘 만들어요. 사람들이 성장하도록 돕는 사업 역할에서 진가를 발휘해요.',
    ('재성','화'): '재물 감각에 火 에너지가 더해지면 마케팅·IT·엔터테인먼트에서 비즈니스 성과가 나요. 트렌드를 빠르게 읽고 수익으로 연결하는 능력이 탁월해요.',
    ('재성','토'): '재성格이 土 기운을 용신으로 삼으면 부동산·건설·물류처럼 실물 자산 분야에서 특히 강해요. 꾸준한 투자와 관리가 장기적인 안정 자산을 만들어줘요.',
    ('재성','금'): '재물 지향과 金 기운이 결합되면 금융·투자·법률 분야에서 날카로운 판단력을 발휘해요. 수익과 리스크를 정밀하게 계산하는 능력이 빛을 발해요.',
    ('재성','수'): '사업적 직관과 水 기운이 만나면 무역·유통·글로벌 비즈니스에서 두각을 나타내요. 국제적인 네트워크와 전략적 사고가 시너지를 만들어요.',
    ('관성','목'): '원칙과 木 기운이 결합되면 교육·의학·상담처럼 사람을 성장시키는 권위 있는 역할에서 탁월해요. 지식과 규율을 통해 신뢰받는 리더가 되는 길이 잘 맞아요.',
    ('관성','화'): '체계와 火 기운이 어우러지면 방송·정치·강연처럼 권위 있는 무대에서 빛을 발해요. 존재감과 원칙이 함께 드러나는 환경에서 영향력이 커져요.',
    ('관성','토'): '관성格에 土 기운이 더해지면 공무원·행정·부동산처럼 안정적 체계 속에서 실력을 발휘해요. 기관·조직에서 신뢰받는 위치가 잘 맞아요.',
    ('관성','금'): '권력 지향과 金 기운의 결합은 군인·법조인·검찰처럼 강력한 권위를 다루는 분야에서 최강의 조합이에요. 규율과 실행력이 빛나는 자리가 맞아요.',
    ('관성','수'): '원칙과 水 기운이 결합되면 외교·연구·국제법처럼 지식과 권위가 맞닿는 분야에서 강해요. 깊은 전략 사고가 체계와 만나 독보적인 경쟁력이 생겨요.',
    ('인성','목'): '학문적 성향과 木 기운이 만나면 교육·의학·출판처럼 지식을 나누는 분야에서 두각을 나타내요. 사람을 성장시키는 일에서 깊은 보람과 성과를 동시에 얻어요.',
    ('인성','화'): '지식 지향에 Fire 기운이 더해지면 강연·방송·컨설팅처럼 아는 것을 세상에 드러내는 일에서 빛을 발해요. 전문가로서의 영향력이 자연스럽게 커져요.',
    ('인성','토'): '인성格이 土 기운을 용신으로 삼으면 행정·부동산·농업처럼 지식을 실용적으로 구현하는 분야에서 안정적인 성과를 만들어요.',
    ('인성','금'): '전문 지향과 金 기운이 결합되면 법조·의료·금융처럼 고도의 전문성이 필요한 분야에서 정밀함이 빛나요. 자격증·전문직 경로가 잘 맞아요.',
    ('인성','수'): '학문과 水 기운의 결합은 연구·철학·무역처럼 깊이 있는 분야에서 독보적인 전문가가 되게 해줘요. 끊임없는 탐구가 당신의 가장 큰 경쟁력이에요.',
}

# 일간(0-9) × 용신오행('목'/'화'/'토'/'금'/'수') 맞춤 코멘트
_ILGAN_YONGSHIN_COMMENT = {
    (0,'목'): '갑목이 木 기운을 용신으로 삼으면 같은 나무의 힘이 더해지는 구조예요. 동료·파트너와의 협력으로 빠르게 성장하고, 의지를 모아 큰 나무를 이루세요.',
    (0,'화'): '갑목에게 火 기운은 내가 가진 에너지를 세상에 드러내는 불꽃이에요. 배운 것을 표현하고 사람들과 소통하는 활동이 당신의 가능성을 활짝 열어줘요.',
    (0,'토'): '갑목에게 土 기운은 뿌리내릴 땅이자 현실적인 결과를 만드는 자리예요. 구체적인 목표와 현실적인 계획에 집중할수록 재물과 성취가 따라와요.',
    (0,'금'): '갑목에게 金 기운은 나를 다듬고 방향을 잡아주는 칼이에요. 규칙과 책임을 통해 나무가 곧게 자라듯, 원칙과 기강이 당신을 더 강하게 만들어요.',
    (0,'수'): '갑목에게 水 기운은 깊이 있는 성장을 가능하게 하는 물이에요. 공부·경험·선배의 조언이 뿌리를 튼튼하게 하고, 큰 성장을 위한 자양분이 돼요.',
    (1,'목'): '을목이 木 기운을 용신으로 삼으면 넝쿨이 지지대를 만난 것처럼 힘이 배가돼요. 주변의 협력자를 잘 활용해 원하는 자리까지 유연하게 올라가세요.',
    (1,'화'): '을목에게 火 기운은 섬세한 감성을 세상과 연결하는 통로예요. 자신의 이야기와 표현을 아끼지 않을수록 사람들이 당신의 매력에 끌려와요.',
    (1,'토'): '을목에게 土 기운은 유연함이 현실로 이어지는 토대예요. 아이디어를 실행으로 옮기고 구체적인 성과를 만들어내는 활동이 운을 열어줘요.',
    (1,'금'): '을목에게 金 기운은 내가 뻗어나가는 방향을 정리해주는 가위예요. 명확한 역할과 책임을 받아들일수록 성장의 속도가 붙어요.',
    (1,'수'): '을목에게 水 기운은 뿌리에 스며드는 촉촉한 자양분이에요. 배움과 사색을 통해 내면을 채울수록 밖으로 드러나는 힘도 커져요.',
    (2,'목'): '병화에게 木 기운은 활활 타오르는 불에 땔감을 더하는 원천이에요. 배경을 쌓고 실력을 키울수록 당신의 빛이 더 오래, 더 강하게 타올라요.',
    (2,'화'): '병화가 火 기운을 용신으로 삼으면 태양이 더 밝게 빛나는 구조예요. 리더십과 존재감을 적극적으로 표출할수록 주변을 이끄는 힘이 커져요.',
    (2,'토'): '병화에게 土 기운은 열정이 결실로 이어지는 연결고리예요. 아이디어에서 끝내지 않고 실행까지 마무리하는 습관이 큰 성과를 만들어요.',
    (2,'금'): '병화에게 金 기운은 넘치는 에너지가 가치로 바뀌는 통로예요. 재물을 다루고 현실적인 이익을 관리하는 능력이 당신의 강점이 돼요.',
    (2,'수'): '병화에게 水 기운은 강렬함을 절제해주는 균형추예요. 원칙과 규율이 열정에 방향을 잡아줄 때 훨씬 더 큰 영향력이 생겨요.',
    (3,'목'): '정화에게 木 기운은 촛불을 오래 태우는 심지 같은 존재예요. 충분한 배움과 내면의 성찰이 당신의 깊은 감수성을 더욱 빛나게 해줘요.',
    (3,'화'): '정화가 火 기운을 용신으로 삼으면 내면의 빛이 더 따뜻하게 퍼지는 구조예요. 진심 어린 표현과 감성적인 교류가 관계를 따뜻하게 이어줘요.',
    (3,'토'): '정화에게 土 기운은 섬세한 능력이 현실에서 인정받는 열쇠예요. 일 처리를 꼼꼼히 마무리하고 결과물을 착실히 쌓아갈수록 인정이 따라와요.',
    (3,'금'): '정화에게 金 기운은 예리한 감각이 가치를 만드는 도구예요. 재물을 현명하게 다루고 분석력을 활용하면 경제적 안정이 빠르게 다가와요.',
    (3,'수'): '정화에게 水 기운은 빛이 너무 강하지 않도록 잡아주는 어둠이에요. 겸손함과 절제를 통해 본래의 섬세함이 더욱 깊어질 수 있어요.',
    (4,'목'): '무토에게 木 기운은 넓은 대지를 깨우는 생기예요. 규율과 책임을 부여받을수록 크고 안정적인 역량이 발휘되는 구조예요.',
    (4,'화'): '무토에게 火 기운은 굳은 땅을 따뜻하게 데워주는 햇살이에요. 신뢰할 수 있는 배경과 지원자가 생기면 당신의 능력이 훨씬 잘 발휘돼요.',
    (4,'토'): '무토가 土 기운을 용신으로 삼으면 산이 더 높아지는 구조예요. 두터운 원칙과 안정감이 강점이 되고, 든든한 존재감으로 신뢰를 얻어요.',
    (4,'금'): '무토에게 金 기운은 땅 속의 보물을 드러내는 역할이에요. 재능을 표현하고 기술을 갈고닦을수록 당신의 가치가 바깥으로 빛나요.',
    (4,'수'): '무토에게 水 기운은 메마른 땅을 적시는 생명수예요. 유연성과 융통성을 발휘할수록 고집에서 벗어나 현실적인 이익이 늘어나요.',
    (5,'목'): '기토에게 木 기운은 부드러운 흙을 단단하게 잡아주는 뿌리예요. 리더십 있는 인물이나 역할이 주어질 때 당신의 능력이 가장 잘 발휘돼요.',
    (5,'화'): '기토에게 火 기운은 촉촉한 흙을 데워주는 온기예요. 신뢰할 수 있는 지원자나 멘토가 옆에 있을 때 가장 안정적으로 성장해요.',
    (5,'토'): '기토가 土 기운을 용신으로 삼으면 비옥한 밭이 더 풍요로워지는 구조예요. 성실함과 꾸준함으로 주변에 신뢰와 결실을 함께 나눠줄 수 있어요.',
    (5,'금'): '기토에게 金 기운은 섬세한 손재주가 더욱 빛나는 원천이에요. 실용적인 기술과 표현 능력을 갈고닦을수록 인정과 수익이 자연스럽게 따라와요.',
    (5,'수'): '기토에게 水 기운은 영양분을 녹여서 흡수하는 촉매예요. 다양한 경험과 지식을 흡수해 실용적으로 활용하는 능력이 강해져요.',
    (6,'목'): '경금에게 木 기운은 날카로운 칼이 깎아야 할 재료예요. 도전하고 개척할 대상이 생길수록 당신의 추진력과 능력이 빛을 발해요.',
    (6,'화'): '경금에게 火 기운은 나를 단련하고 벼리는 용광로예요. 엄격한 기준과 통제가 더해질수록 원칙 있는 리더십으로 신뢰를 쌓을 수 있어요.',
    (6,'토'): '경금에게 土 기운은 날카로움을 보호하고 뒷받침해주는 배경이에요. 든든한 지원자나 탄탄한 기반이 생길 때 능력이 가장 안정적으로 발휘돼요.',
    (6,'금'): '경금이 金 기운을 용신으로 삼으면 강철이 더욱 단단해지는 구조예요. 원칙과 기준을 더욱 확고하게 세울수록 신뢰도와 영향력이 커져요.',
    (6,'수'): '경금에게 水 기운은 날카로움이 지혜로 이어지는 흐름이에요. 실력을 갈고닦고 전략적으로 흘러가는 능력이 더욱 강해질 수 있어요.',
    (7,'목'): '신금에게 木 기운은 예리한 감각이 실용적으로 쓰이는 무대예요. 다채로운 도전과 현장 경험이 당신의 섬세함을 더욱 가치 있게 만들어요.',
    (7,'화'): '신금에게 火 기운은 빛나는 보석을 더욱 선명하게 드러내는 열기예요. 명확한 원칙과 책임감이 더해질 때 당신의 우아한 능력이 더욱 빛나요.',
    (7,'토'): '신금에게 土 기운은 보석의 가치를 지켜주는 토양이에요. 안정적인 환경과 지원자가 있을 때 당신의 섬세한 능력이 가장 잘 꽃피워요.',
    (7,'금'): '신금이 金 기운을 용신으로 삼으면 보석이 더욱 정교해지는 구조예요. 완벽함을 추구하는 성향이 강점이 되고, 전문성이 높아질수록 진가를 인정받아요.',
    (7,'수'): '신금에게 水 기운은 예리함이 섬세한 직관으로 이어지는 흐름이에요. 지식과 통찰을 깊이 흡수할수록 독보적인 전문가로 성장해요.',
    (8,'목'): '임수에게 木 기운은 넘치는 에너지를 성장과 결실로 이끄는 흐름이에요. 생산적인 활동에 에너지를 쏟을수록 재능이 구체적인 성과로 연결돼요.',
    (8,'화'): '임수에게 火 기운은 방대한 흐름을 현실적인 이익으로 연결하는 열원이에요. 재물과 경제적 활동에 집중할수록 풍요로움이 쌓여가요.',
    (8,'토'): '임수에게 土 기운은 흐르는 강물에 방향을 만들어주는 제방이에요. 원칙과 규율이 잡힐수록 방대한 에너지가 더욱 효율적으로 쓰여요.',
    (8,'금'): '임수에게 金 기운은 물이 맑게 솟아오르는 원천이에요. 배움과 지식, 조언자가 풍부할수록 지혜가 더욱 깊고 강하게 흘러요.',
    (8,'수'): '임수가 水 기운을 용신으로 삼으면 강물이 더욱 거세지는 구조예요. 유연하고 포용적인 리더십으로 주변 사람들을 자연스럽게 이끌 수 있어요.',
    (9,'목'): '계수에게 木 기운은 빗물이 스며들어 새싹을 틔우듯 재능이 결실로 이어지는 흐름이에요. 작은 노력도 성실히 쌓아갈수록 의미 있는 성과가 나와요.',
    (9,'화'): '계수에게 火 기운은 섬세한 감성이 현실적인 가치로 연결되는 따뜻한 불빛이에요. 감성 자원을 성과로 이어가는 활동에서 운이 열려요.',
    (9,'토'): '계수에게 土 기운은 맑은 빗물을 담아두는 항아리예요. 체계와 규율을 받아들일수록 섬세함이 흐트러지지 않고 안정적으로 유지돼요.',
    (9,'금'): '계수에게 金 기운은 직관이 더욱 날카로운 통찰로 이어지는 원천이에요. 깊이 있는 학습과 전문 지식을 쌓을수록 독보적인 능력이 빛나요.',
    (9,'수'): '계수가 水 기운을 용신으로 삼으면 빗물이 모여 맑은 샘을 이루는 구조예요. 감수성과 직관을 더욱 깊게 발휘하고, 세밀한 통찰력이 강점이 돼요.',
}

_OH_SUPPLEMENT = {
    '목': {
        'icon': '🌿', 'organ': '간·담·눈·근육',
        'colors': [('#22c55e','초록'), ('#3b82f6','파랑'), ('#14b8a6','청록')],
        'direction': '동쪽', 'number': '3, 8', 'taste': '신맛',
        'foods': ['레몬·매실·사과 등 신 과일', '시금치·브로콜리 등 녹색 채소', '식초 활용 요리'],
        'items': ['화분·식물 키우기', '목재 소품·책상', '초록·파랑 계열 소품'],
        'activities': ['아침 스트레칭·요가', '숲속 산책·등산', '창의적 글쓰기·계획 세우기'],
        'tip': '동쪽 창가 자리나 식물이 잘 자라는 환경이 좋아요.',
    },
    '화': {
        'icon': '🔥', 'organ': '심장·소장·혀·혈관',
        'colors': [('#ef4444','빨강'), ('#f97316','주황'), ('#ec4899','분홍')],
        'direction': '남쪽', 'number': '2, 7', 'taste': '쓴맛',
        'foods': ['씀바귀·여주 등 쓴 채소', '붉은 과일 (토마토·딸기·석류)', '홍차·루이보스티'],
        'items': ['캔들·조명 밝히기', '빨강·주황 계열 소품', '삼각형 패턴'],
        'activities': ['달리기·자전거 등 활기찬 운동', '사교 모임·네트워킹', '음악 듣기·댄스'],
        'tip': '남향 자리나 밝은 조명 환경에서 에너지가 살아나요.',
    },
    '토': {
        'icon': '🏔️', 'organ': '위·비장·근육·입',
        'colors': [('#eab308','황색'), ('#92400e','갈색'), ('#d4b896','베이지')],
        'direction': '중앙', 'number': '5, 10', 'taste': '단맛',
        'foods': ['단호박·고구마·옥수수', '꿀·대추·견과류', '황색 채소 (당근·생강)'],
        'items': ['도자기·토기 소품', '황토·베이지 인테리어', '사각형 패턴'],
        'activities': ['명상·마음챙김', '정원 가꾸기·텃밭', '요리·베이킹'],
        'tip': '안정된 중앙 자리, 흙냄새 나는 자연 환경이 좋아요.',
    },
    '금': {
        'icon': '💎', 'organ': '폐·대장·피부·코',
        'colors': [('#f8fafc','흰색'), ('#94a3b8','은색'), ('#e2e8f0','회색')],
        'direction': '서쪽', 'number': '4, 9', 'taste': '매운맛',
        'foods': ['무·배·도라지', '마늘·고추·생강', '흰색 음식 (두부·마)'],
        'items': ['금속 소품·악기', '흰색·실버 인테리어', '원형·구형 패턴'],
        'activities': ['호흡법·명상', '정리정돈·미니멀라이프', '가을 산행·건식 사우나'],
        'tip': '서쪽 창가나 깔끔하게 정돈된 환경이 금 기운을 강화해요.',
    },
    '수': {
        'icon': '💧', 'organ': '신장·방광·귀·뼈',
        'colors': [('#1e40af','남색'), ('#1d4ed8','짙은 파랑'), ('#1e1b4b','검정')],
        'direction': '북쪽', 'number': '1, 6', 'taste': '짠맛',
        'foods': ['미역·다시마·해산물', '검은콩·흑깨·블루베리', '된장·간장 등 발효 음식'],
        'items': ['수족관·탁상 분수', '검정·남색 소품', '물결·파도 패턴'],
        'activities': ['수영·목욕·반신욕', '독서·사색·글쓰기', '밤 산책·달 보기'],
        'tip': '북쪽 방향이나 물이 보이는 환경에서 집중력과 지혜가 강화돼요.',
    },
}

_WONJIN_PAIRS = [
    frozenset([0,7]), frozenset([1,6]), frozenset([2,9]),
    frozenset([3,8]), frozenset([4,11]), frozenset([5,10]),
]

def _sewoon_hyeong_wonjin(pil_jijis, sw_ji):
    pil_set = set(pil_jijis)
    hyeong = []
    if sw_ji in {0, 3} and ({0, 3} - {sw_ji}) & pil_set:
        hyeong.append('자묘형')
    if sw_ji in {2, 5, 8} and {2, 5, 8} & pil_set:
        hyeong.append('인사신형')
    if sw_ji in {1, 7, 10} and {1, 7, 10} & pil_set:
        hyeong.append('축술미형')
    if sw_ji in {4, 6, 9, 11} and sw_ji in pil_set:
        hyeong.append('자형')
    wonjin = []
    for _pair in _WONJIN_PAIRS:
        if sw_ji in _pair:
            _other = next(iter(_pair - {sw_ji}))
            if _other in pil_set:
                wonjin.append(f'원진({JIJI[sw_ji]}{JIJI[_other]})')
    return hyeong, wonjin

def _render_sewoon_section(name, pillars, birth_year, daeun, card_id="main", gender="남", no_time=False):
    if no_time:
        st.caption("⚠ 시주(時柱) 없이 계산된 결과예요. 태어난 시간을 알면 더 정확해져요.")
    cur = datetime.now(_KST).year
    ilgan = pillars[2][0]
    sewoon = get_sewoon(birth_year, past=5, future=10)

    def _daeun_str(y):
        for _, yr, dg, dj in daeun:
            if yr <= y < yr + 10:
                return f'{CHEONGAN[dg]}{JIJI[dj]}'
        return '─'

    _GRADE_TL = {
        '대길': ('#065f46','#d1fae5','#34d399','⬆⬆'),
        '길':   ('#166534','#f0fdf4','#86efac','⬆'),
        '중립': ('#1e40af','#eff6ff','#93c5fd','→'),
        '주의': ('#c2410c','#fff7ed','#fdba74','⬇'),
        '흉':   ('#991b1b','#fff1f2','#fca5a5','⬇⬇'),
        '대흉': ('#7f1d1d','#fce7f3','#f9a8d4','⚠'),
    }
    tl_html = '<div style="position:relative;padding-left:28px;margin:8px 0;">'
    tl_html += '<div style="position:absolute;left:12px;top:0;bottom:0;width:2px;background:#e5e7eb;"></div>'
    pil_jijis = [p[1] for p in pillars]
    daeun_yrs = {yr for _, yr, _, _ in daeun}
    _sw_gm = get_gongmang(*pillars[2])
    for y, age, yg, yj in sewoon:
        ss_g, ss_j = _sewoon_ss(ilgan, yg, yj)
        # 등급은 십성(정재=길…)이 아니라 용신·기신 기준 — 아래 세운 해설과 같은 판정(un_grade)
        grade = un_grade(pillars, yg, yj)['grade']
        desc = sewoon_ss_text(ss_g, pillars)
        tc, bg, bd, icon = _GRADE_TL.get(grade, ('#374151','#f9fafb','#e5e7eb','→'))
        is_cur = (y == cur)
        dot_bg = tc if not is_cur else '#f59e0b'
        dot_border = '3px solid #f59e0b' if is_cur else f'2px solid {bd}'
        card_bg = '#fffbeb' if is_cur else bg
        card_bd = '#fbbf24' if is_cur else bd
        cur_tag = '<span style="font-size:0.72rem;background:#fef3c7;color:#92400e;border-radius:3px;padding:1px 5px;margin-left:5px;font-weight:700;">올해</span>' if is_cur else ''
        daeun_s = _daeun_str(y)
        grade_chip = (
            f'<span style="background:{bg};border:1px solid {bd};color:{tc};'
            f'padding:2px 9px;border-radius:10px;font-size:0.75rem;font-weight:700;">'
            f'{icon} {grade}</span>'
        )
        _hy, _wj = _sewoon_hyeong_wonjin(pil_jijis, yj)
        _hw_chips = ''.join(
            f'<span style="background:#fef2f2;border:1px solid #fca5a5;color:#b91c1c;'
            f'padding:1px 7px;border-radius:8px;font-size:0.7rem;white-space:nowrap;display:inline-block;margin-top:2px;font-weight:600;margin-right:4px;">⚡ {h}</span>'
            for h in _hy
        ) + ''.join(
            f'<span style="background:#fff7ed;border:1px solid #fed7aa;color:#c2410c;'
            f'padding:1px 7px;border-radius:8px;font-size:0.7rem;white-space:nowrap;display:inline-block;margin-top:2px;font-weight:600;margin-right:4px;">😤 {w}</span>'
            for w in _wj
        )
        _hw_row = f'<span style="margin-left:8px;">{_hw_chips}</span>' if _hw_chips else ''
        # 대운 교체 시점 체크
        if y in daeun_yrs:
            _da_tag, _da_st = '🔄 대운 교체', 'background:#fef3c7;border:1px solid #fcd34d;color:#92400e;'
        elif (y + 1) in daeun_yrs:
            _da_tag, _da_st = '⏳ 교체 임박', 'background:#fff7ed;border:1px solid #fed7aa;color:#c2410c;'
        elif (y - 1) in daeun_yrs:
            _da_tag, _da_st = '✨ 새 대운', 'background:#f5f3ff;border:1px solid #c4b5fd;color:#7c3aed;'
        else:
            _da_tag, _da_st = '', ''
        _da_chip = (
            f'<span style="{_da_st}padding:1px 7px;border-radius:8px;'
            f'font-size:0.7rem;font-weight:700;margin-left:5px;white-space:nowrap;display:inline-block;">{_da_tag}</span>'
        ) if _da_tag else ''
        _cl = _get_combo_label(pillars, daeun, y)
        if _cl and _cl in _COMBO_CHIP:
            _ctc, _cbg, _cbd = _COMBO_CHIP[_cl]
            _combo_chip = (
                f'<span style="color:{_ctc};background:{_cbg};border:1px solid {_cbd};'
                f'padding:1px 7px;border-radius:8px;font-size:0.7rem;white-space:nowrap;display:inline-block;margin-top:2px;font-weight:700;margin-left:5px;">'
                f'대운×세운 {_cl}</span>'
            )
        else:
            _combo_chip = ''
        _gm_chip = (
            '<span style="background:#1f2937;color:#f9fafb;border:1px solid #374151;'
            'padding:1px 7px;border-radius:8px;font-size:0.7rem;white-space:nowrap;display:inline-block;margin-top:2px;font-weight:700;margin-left:5px;">'
            '⬛ 공망</span>'
        ) if yj in _sw_gm else ''
        tl_html += (
            f'<div style="position:relative;margin-bottom:9px;">'
            f'<div style="position:absolute;left:-20px;top:11px;width:10px;height:10px;'
            f'border-radius:50%;background:{dot_bg};border:{dot_border};"></div>'
            f'<div style="background:{card_bg};border:1px solid {card_bd};border-radius:10px;padding:9px 13px;">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;">'
            f'<div style="font-size:0.88rem;font-weight:700;color:#111827;">'
            f'{y}년{cur_tag} '
            f'<span style="font-size:0.78rem;font-weight:400;color:#6b7280;">{age}세 · {CHEONGAN[yg]}{JIJI[yj]}년 · 대운 {daeun_s}</span>'
            f'</div>{grade_chip}</div>'
            f'<div style="font-size:0.8rem;color:#374151;margin-top:4px;">'
            f'천간 {ss_g} · 지지 {ss_j}{_hw_row}{_da_chip}{_combo_chip}{_gm_chip}</div>'
            f'</div></div>'
        )
    tl_html += '</div>'
    st.markdown(tl_html, unsafe_allow_html=True)
    st.divider()
    _narr(analyze_sewoon_narrative(name, pillars, birth_year, gender=gender))

    # 세운 월운 연동
    st.markdown(
        '<div style="font-size:0.82rem;font-weight:700;color:#6d28d9;margin:14px 0 6px;">'
        '🌙 월운 상세 조회</div>',
        unsafe_allow_html=True,
    )
    _sw_yrs = [_y for _y, *_ in sewoon]
    _safe_n = (name or 'default').replace(' ', '_')
    _sw_sel_yr = st.selectbox(
        '세운 연도 선택 → 해당 연도 12개월 월운',
        options=_sw_yrs,
        index=_sw_yrs.index(cur) if cur in _sw_yrs else 0,
        format_func=lambda _y: f'{_y}년 ({_y - birth_year + 1}세)',
        key=f'sw_wolun_{_safe_n}_{card_id}',
    )
    _render_wolun_section(
        pillars, birth_year, name=name,
        card_id=f'sw_{_safe_n}_{card_id}', fixed_year=_sw_sel_yr,
        gender=gender, no_time=no_time,
    )


def _render_wolun_section(pillars, year, name="", card_id="main", rel_status='솔로', fixed_year=None, gender="남", no_time=False):
    if no_time:
        st.caption("⚠ 시주(時柱) 없이 계산된 결과예요. 태어난 시간을 알면 더 정확해져요.")
    cur = datetime.now(_KST).year
    cur_date = datetime.now(_KST).date()
    ilgan = pillars[2][0]

    safe_name = name.replace(" ", "_") if name else "default"
    if fixed_year is not None:
        sel_year = fixed_year
    else:
        sel_key = f"wolun_year_{safe_name}_{card_id}"
        year_range = list(range(cur - 2, cur + 4))
        sel_year = st.select_slider(
            "조회할 연도 선택",
            options=year_range,
            value=cur,
            key=sel_key,
        )

    wolun = get_wolun(sel_year)

    _, ya_name, _, _, _ = get_yongshin(pillars)
    _, _, ki_list = get_gyeokguk(pillars)
    ki_ohs = {OHAENG_NAMES[k] for k in ki_list}

    _GRADE_COLOR = {
        '대길': ('#1b5e20', '#e8f5e9', '#2e7d32'),
        '길':   ('#2e7d32', '#f1f8e9', '#4caf50'),
        '중립': ('#1565c0', '#e3f2fd', '#1976d2'),
        '주의': ('#e65100', '#fff3e0', '#ff9800'),
        '흉':   ('#b71c1c', '#ffebee', '#ef5350'),
        '대흉': ('#7f0000', '#fce4ec', '#c62828'),
    }

    months = []
    cur_idx = None
    for i, (label, st_dt, mg, mj) in enumerate(wolun):
        end_dt = wolun[i + 1][1].date() if i + 1 < len(wolun) else None
        is_cur = (st_dt.date() <= cur_date and (end_dt is None or cur_date < end_dt))
        if is_cur:
            cur_idx = i
        ss_g = get_sipseong(ilgan, OHAENG_IDX[mg], mg % 2)
        ss_j = get_sipseong(ilgan, OHAENG_IDX_J[mj], JIJI_EUYANG[mj])
        # 등급은 용신·기신 기준(un_grade). 문구는 세운용이라 '한 해'를 '한 달'로 바꿔 쓴다
        _mgr = un_grade(pillars, mg, mj)
        grade = _mgr['grade']
        desc = sewoon_ss_text(ss_g, pillars).replace('한 해예요', '한 달이에요').replace('한 해', '한 달').replace('이 해', '이달')
        mg_oh = OHAENG_NAMES[OHAENG_IDX[mg]]
        months.append({
            'label': label,
            'date': st_dt.strftime('%m/%d'),
            'gaji': f'{CHEONGAN[mg]}{JIJI[mj]}',
            'ss_g': ss_g,
            'ss_j': ss_j,
            'grade': grade,
            'desc': desc,
            'is_cur': is_cur,
            'is_next': False,
            # 월운 해설의 용신달·기신달 표시와 같은 기준 (천간·지지 모두 봄, 섞인 달은 표시 안 함)
            'is_yong': _mgr['yong_in'] and not _mgr['ki_in'],
            'is_ki':   bool(_mgr['ki_in']) and not _mgr['yong_in'],
        })

    if cur_idx is not None and cur_idx + 1 < len(months):
        months[cur_idx + 1]['is_next'] = True

    # ── 이달/다음달 강조 카드 (현재 연도만 표시) ──
    if sel_year == cur:
        cur_m  = next((m for m in months if m['is_cur']),  None)
        next_m = next((m for m in months if m['is_next']), None)
        if cur_m or next_m:
            cols = st.columns(2)
            pairs = [(cols[0], cur_m, '🌙 이달', '#7c4dff'),
                     (cols[1], next_m, '🔮 다음달', '#546e7a')]
            for col, mdata, badge, bcol in pairs:
                if not mdata:
                    continue
                tc, bg, ac = _GRADE_COLOR.get(mdata['grade'], ('#546e7a', '#f5f5f5', '#78909c'))
                _border = f'2px solid {bcol}' if mdata['is_cur'] else '1px solid #ddd'
                _short = mdata['desc'][:65] + '…' if len(mdata['desc']) > 65 else mdata['desc']
                if mdata['is_yong']:
                    _yk_badge = '<span style="font-size:0.7rem;font-weight:700;color:#065f46;background:#d1fae5;border:1px solid #6ee7b7;border-radius:10px;padding:2px 9px;margin-left:6px;">🟢 용신달</span>'
                elif mdata['is_ki']:
                    _yk_badge = '<span style="font-size:0.7rem;font-weight:700;color:#991b1b;background:#fee2e2;border:1px solid #fca5a5;border-radius:10px;padding:2px 9px;margin-left:6px;">🔴 기신달</span>'
                else:
                    _yk_badge = ''
                with col:
                    st.markdown(f"""
<div style="background:{bg}; border:{_border}; border-radius:14px; padding:16px; text-align:center; min-height:165px;">
  <div style="font-size:0.72rem; color:{bcol}; font-weight:700; margin-bottom:6px; letter-spacing:0.05em;">{badge}</div>
  <div style="font-size:1.55rem; font-weight:800; letter-spacing:0.05em; margin-bottom:2px;">{mdata['gaji']}</div>
  <div style="font-size:0.78rem; color:#666; margin-bottom:8px;">{mdata['label']} · {mdata['date']}{_yk_badge}</div>
  <div style="display:inline-block; font-size:0.72rem; font-weight:700; color:{tc}; background:{ac}22; padding:3px 10px; border-radius:20px; margin-bottom:10px;">{mdata['grade']} · {_tip(mdata['ss_g'])}</div>
  <div style="font-size:0.78rem; color:#444; line-height:1.55; text-align:left;">{_short}</div>
</div>""", unsafe_allow_html=True)
            st.markdown("<div style='margin-top:4px;'></div>", unsafe_allow_html=True)

    # ── 12달 미니 카드 그리드 ── (HTML 그리드 하나로: 화면 폭에 맞춰 칸 수가 바뀌고 순서가 유지된다)
    st.markdown("<div style='margin-top:14px; margin-bottom:6px; font-size:0.85rem; color:#555; font-weight:600;'>📅 월별 운세 한눈에 보기</div>", unsafe_allow_html=True)
    _gcards = []
    for m in months:
        tc, bg, ac = _GRADE_COLOR.get(m['grade'], ('#546e7a', '#f5f5f5', '#78909c'))
        border_style = f'1px solid {ac}88'
        card_bg = bg
        label_extra = ''
        if m['is_cur']:
            label_extra = ' ★'
            border_style = '2px solid #7c4dff'
            card_bg = '#f3eeff'
        elif m['is_next']:
            label_extra = ' ▷'
        if m['is_yong']:
            _g_yk = '<div style="font-size:0.7rem;font-weight:700;color:#065f46;background:#d1fae5;border-radius:8px;padding:1px 6px;margin-top:3px;display:inline-block;white-space:nowrap;">용신달</div>'
        elif m['is_ki']:
            _g_yk = '<div style="font-size:0.7rem;font-weight:700;color:#991b1b;background:#fee2e2;border-radius:8px;padding:1px 6px;margin-top:3px;display:inline-block;white-space:nowrap;">기신달</div>'
        else:
            _g_yk = ''
        _gcards.append(
            f'<div style="background:{card_bg};border:{border_style};border-radius:10px;padding:8px 6px;text-align:center;">'
            f'<div style="font-size:0.72rem;color:#888;margin-bottom:2px;white-space:nowrap;">{m["label"]} · {m["date"]}{label_extra}</div>'
            f'<div style="font-size:1.05rem;font-weight:700;margin-bottom:3px;">{m["gaji"]}</div>'
            f'<div style="font-size:0.72rem;font-weight:600;color:{tc};background:{ac}22;display:inline-block;padding:2px 7px;border-radius:10px;margin-bottom:2px;">{m["grade"]}</div>'
            f'<div style="font-size:0.72rem;color:#777;">{_tip(m["ss_g"])}</div>'
            f'{_g_yk}</div>'
        )
    st.markdown(
        '<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(92px,1fr));gap:8px;">'
        + ''.join(_gcards) + '</div>', unsafe_allow_html=True)

    st.divider()
    with st.expander("월별 상세 해설", expanded=False):
        st.markdown(_md(analyze_wolun_detail(name, pillars, sel_year, rel_status=rel_status, gender=gender)))


def _render_sal_detail(pillars):
    gil, hyung = check_sal(pillars)
    all_sal = gil + hyung

    if not all_sal:
        st.info("특별히 강조되는 신살이 없어요.")
        return

    gil_items  = [(s, True)  for s in gil]
    hyung_items = [(s, False) for s in hyung]

    for sal_str, is_gil in gil_items + hyung_items:
        sal_key = next((k for k in _SAL_DESC if sal_str.startswith(k)), None)
        desc    = _SAL_DESC.get(sal_key, '')   if sal_key else ''
        modern  = _SAL_MODERN.get(sal_key, '') if sal_key else ''
        color  = "#d4edda" if is_gil else "#fff3cd"
        border = "#28a745" if is_gil else "#ffc107"
        tag    = "✨ 길신" if is_gil else "⚠ 흉살"

        trad_block = (
            f'<div style="margin-top:6px;">'
            f'<span style="font-size:0.72rem;font-weight:600;color:#666;letter-spacing:.04em;">📜 전통 풀이</span><br>'
            f'<span style="font-size:0.88rem;color:#1a1a1a;">{desc}</span>'
            f'</div>'
        ) if desc else ''

        modern_block = (
            f'<div style="margin-top:6px;padding-top:6px;border-top:1px dashed #bbb;">'
            f'<span style="font-size:0.72rem;font-weight:600;color:#666;letter-spacing:.04em;">💡 현대 풀이</span><br>'
            f'<span style="font-size:0.88rem;color:#1a1a1a;">{modern}</span>'
            f'</div>'
        ) if modern else ''

        st.markdown(
            f'<div style="background:{color};border-left:4px solid {border};'
            f'border-radius:6px;padding:10px 14px;margin:6px 0;color:#1a1a1a;">'
            f'<b style="font-size:1rem;color:#1a1a1a;">{sal_str}</b>'
            f' <span style="font-size:0.78rem;color:#555;">{tag}</span>'
            f'{trad_block}{modern_block}'
            f'</div>',
            unsafe_allow_html=True,
        )


def _render_daewoon_table(start_age, forward, daeun):
    cur = datetime.now(_KST).year
    st.caption(f"대운 방향: {'순행' if forward else '역행'}  /  {start_age}세 시작")

    rows = []
    for age, yr, dg, dj in daeun:
        rows.append({
            '기간': f"{age}세 ({yr}~{yr+9})",
            '대운': f"{CHEONGAN[dg]}{JIJI[dj]}",
            '오행': f"{OHAENG_G[dg]}{OHAENG_J[dj]}",
            '현재': '★ 현재' if yr <= cur < yr + 10 else '',
        })
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)


def _get_holidays(year: int) -> dict:
    """양력 날짜 → 공휴일 이름 딕셔너리 반환. 음력 연휴는 KoreanLunarCalendar로 변환."""
    h = {}

    # ── 법정 공휴일 (고정) ──────────────────────────────────────
    fixed = {
        (1,  1): "신정",
        (3,  1): "삼일절",
        (5,  5): "어린이날",
        (6,  6): "현충일",
        (8, 15): "광복절",
        (10, 3): "개천절",
        (10, 9): "한글날",
        (12,25): "성탄절",
    }
    for (m, d), name in fixed.items():
        h[(year, m, d)] = name

    # ── 음력 기반 공휴일 변환 ────────────────────────────────────
    lc = KoreanLunarCalendar()

    def _lunar(lm, ld, label):
        try:
            lc.setLunarDate(year, lm, ld, False)
            s = lc.SolarIsoFormat()
            sy, sm, sd = map(int, s.split('-'))
            h[(sy, sm, sd)] = label
        except Exception:
            pass

    # 설날 (음력 1/1) + 전날 + 다음날
    _lunar(1, 1, "설날")
    try:
        lc.setLunarDate(year, 1, 1, False)
        s = lc.SolarIsoFormat()
        sy, sm, sd = map(int, s.split('-'))
        from datetime import timedelta
        d_obj = datetime(sy, sm, sd).date()
        prev = d_obj - timedelta(days=1)
        nxt  = d_obj + timedelta(days=1)
        h[(prev.year, prev.month, prev.day)] = "설날연휴"
        h[(nxt.year,  nxt.month,  nxt.day)]  = "설날연휴"
    except Exception:
        pass

    # 석가탄신일 (음력 4/8)
    _lunar(4, 8, "부처님오신날")

    # 추석 (음력 8/15) + 전날 + 다음날
    _lunar(8, 15, "추석")
    try:
        lc.setLunarDate(year, 8, 15, False)
        s = lc.SolarIsoFormat()
        sy, sm, sd = map(int, s.split('-'))
        from datetime import timedelta
        d_obj = datetime(sy, sm, sd).date()
        prev = d_obj - timedelta(days=1)
        nxt  = d_obj + timedelta(days=1)
        h[(prev.year, prev.month, prev.day)] = "추석연휴"
        h[(nxt.year,  nxt.month,  nxt.day)]  = "추석연휴"
    except Exception:
        pass

    return h


def _render_ilchin_calendar(year, month, pillars=None):
    _OH_BG = {'목':'#f1f8e9','화':'#fde8f0','토':'#fff8e1','금':'#f5f5f5','수':'#e3f2fd'}

    ya_name = ''; ki_names = []; ilji = -1
    if pillars:
        ya_name, ki_names = get_yongki(pillars)
        ilji = pillars[2][1]

    lc = KoreanLunarCalendar()
    holidays = _get_holidays(year)
    days_in_month = _cal_mod.monthrange(year, month)[1]
    first_wd      = (_cal_mod.weekday(year, month, 1) + 1) % 7   # 0=일
    today         = datetime.now(_KST).date()

    cells = [None] * first_wd
    for d in range(1, days_in_month + 1):
        dg, dj = get_ilchin(year, month, d)
        try:
            lc.setSolarDate(year, month, d)
            lunar_str = ('윤' if lc.isIntercalation else '') + f'{lc.lunarMonth}/{lc.lunarDay}'
        except Exception:
            lunar_str = ''

        dj_oh = OHAENG_NAMES[OHAENG_IDX_J[dj]]
        dg_oh = OHAENG_NAMES[OHAENG_IDX[dg]]
        is_yong = is_ki = hap = chung = False
        grade = None
        if pillars:
            # 용신·기신 표시는 엔진의 ilchin_grade 판정을 따른다 (기신이 한 글자만 있어도 표시하던 것 → 주의·흉일인 날만)
            _ig = ilchin_grade(pillars, dg, dj)
            grade   = _ig['grade']
            is_yong = grade in ('대길', '길일')
            is_ki   = grade in ('주의', '흉일')
            pair    = frozenset([ilji, dj])
            hap     = pair in YUKAHP
            chung   = any(pair == c for c in JIJI_CHUNG)

        holiday_name = holidays.get((year, month, d), '')

        cells.append({
            'd': d, 'dg': dg, 'dj': dj,
            'ganji': CHEONGAN[dg] + JIJI[dj],
            'emoji': _JIJI_EMOJI[dj],
            'lunar': lunar_str,
            'bg': _OH_BG.get(dj_oh, '#fff'),
            'is_yong': is_yong, 'is_ki': is_ki,
            'hap': hap, 'chung': chung, 'grade': grade,
            'is_today': datetime(year, month, d).date() == today,
            'holiday': holiday_name,
        })

    while len(cells) % 7:
        cells.append(None)

    hdr_labels = ['<span style="color:#ef9a9a">일</span>',
                  '월','화','수','목','금',
                  '<span style="color:#90caf9">토</span>']
    html = [
        '<div style="overflow-x:auto;-webkit-overflow-scrolling:touch;margin:4px 0 8px 0;">',
        '<table style="width:100%;min-width:300px;border-collapse:collapse;table-layout:fixed;border-radius:8px;overflow:hidden;">',
        '<colgroup>' + '<col style="width:14.28%;">' * 7 + '</colgroup><tr>',
    ]
    for lbl in hdr_labels:
        html.append(
            f'<th style="background:#4a4a8a;color:#fff;padding:8px 2px;'
            f'text-align:center;font-size:0.82rem;font-weight:700;'
            f'letter-spacing:0.02em;">{lbl}</th>'
        )
    html.append('</tr>')

    for row_i in range(0, len(cells), 7):
        html.append('<tr>')
        for col_i, cell in enumerate(cells[row_i:row_i+7]):
            if cell is None:
                html.append(
                    '<td style="border:1px solid #ebebf2;background:#f5f5fa;'
                    'padding:3px;min-height:72px;"></td>'
                )
                continue

            is_holiday = bool(cell['holiday'])
            is_sunday  = col_i == 0
            is_sat     = col_i == 6

            _gr = cell['grade']
            _hap = cell['hap']; _chung = cell['chung']
            # 등급별 (배경, 테두리색, 칩색, 칩 글자) — 날짜 해설의 판정(ilchin_grade)과 같은 값
            _GR_STYLE = {
                '대길': ('#c8f7d4', '#00897b', '#00897b', '대길'),
                '길일': ('#e8f5e9', '#43a047', '#43a047', '길'),
                '합일': (None,      '#1e88e5', '#1e88e5', '합'),
                '충일': (None,      '#e53935', '#e53935', '충'),
                '주의': ('#fff8e1', '#fb8c00', '#fb8c00', '주의'),
                '흉일': ('#ffe9e6', '#c62828', '#c62828', '흉'),
            }
            _gs = _GR_STYLE.get(_gr)

            if cell['is_today']:
                bg = '#ede7f6'
            elif is_holiday:
                bg = '#fdecea'
            elif _gs and _gs[0]:
                bg = _gs[0]
            else:
                bg = cell['bg']

            if _gs:
                bw, bc = '2px', _gs[1]
            else:
                bw, bc = '1px', '#e0e0ec'

            if is_holiday or is_sunday:
                dc = '#e53935'
            elif is_sat:
                dc = '#42a5f5'
            else:
                dc = '#1a1a2e'

            today_ring = (
                'outline:2px solid #7c4dff;outline-offset:-2px;border-radius:4px;'
                if cell['is_today'] else ''
            )

            holiday_html = ''
            if cell['holiday']:
                hname = cell['holiday']
                holiday_html = (
                    f'<div style="font-size:0.72rem;color:#c62828;font-weight:700;'
                    f'line-height:1.1;margin-bottom:1px;white-space:nowrap;overflow:hidden;'
                    f'text-overflow:ellipsis;">{hname}</div>'
                )

            tags = ''
            if _gs:
                tags = (f'<span style="font-size:0.72rem;background:{_gs[2]};color:#fff;border-radius:3px;'
                        f'padding:0 3px;margin:0 1px 1px 0;display:inline-block;white-space:nowrap;">{_gs[3]}</span>')

            html.append(
                f'<td style="border:{bw} solid {bc};background:{bg};padding:4px 3px 3px 4px;'
                f'vertical-align:top;min-height:72px;{today_ring}">'
                f'<div style="font-size:0.9rem;font-weight:700;color:{dc};line-height:1.2;">{cell["d"]}</div>'
                f'{holiday_html}'
                f'<div style="font-size:0.75rem;color:#aaa;line-height:1.2;">음 {cell["lunar"]}</div>'
                f'<div style="font-size:0.78rem;color:#333;font-weight:600;line-height:1.3;">{cell["ganji"]}</div>'
                f'<div style="font-size:0.75rem;line-height:1.2;">{cell["emoji"]}</div>'
                f'<div style="margin-top:1px;">{tags}</div>'
                f'</td>'
            )
        html.append('</tr>')

    html.append('</table></div>')

    st.markdown('\n'.join(html), unsafe_allow_html=True)

    # 범례
    _lg = ('<div class="cal-legend">'
           '<span><i style="background:#ede7f6;outline:2px solid #7c4dff;"></i>오늘</span>'
           '<span><i style="background:#fdecea;"></i>공휴일</span>')
    if pillars:
        _lg += '<br>'
        for _lt, _lc in (('대길', '#00897b'), ('길', '#43a047'), ('합', '#1e88e5'), ('충', '#e53935'),
                         ('주의', '#fb8c00'), ('흉', '#c62828')):
            _lg += f'<span><b style="background:{_lc};">{_lt}</b></span>'
    _lg += ('<br><span>그 외 칸 색 = 그날 지지의 오행</span>'
            + ''.join(f'<span><i style="background:{_c};"></i>{_o}</span>' for _o, _c in _OH_BG.items())
            + '</div>')
    st.markdown(_lg, unsafe_allow_html=True)
    if pillars:
        with st.expander("용어 설명", expanded=False):
            st.markdown("""
| 표시 | 의미 |
|------|------|
| **대길** | 용신 기운이 강하게 들어오는 날. 미뤄둔 일을 움직이기 좋음. |
| **길** | 용신 기운이 들어오는 날. 흐름이 순조로운 편. |
| **합** | 일진이 내 일지와 합을 이루는 날. 인연·만남·결합에 유리. |
| **충** | 일진이 내 일지와 충돌하는 날. 변화·이동이 생기기 쉬움. |
| **주의** | 기신 기운이 들어오는 날. 무리하지 말고 평소대로. |
| **흉** | 기신 기운이 강한 날. 큰 결정·계약·다툼은 다른 날로. |

용신(用神)은 내 사주에 필요한 기운, 기신(忌神)은 부담이 되는 기운이에요. 아래 날짜별 상세 분석과 같은 기준으로 표시해요.
""")



# ─────────────────────────────────────────────────────────────
_profile_transfer_panel()   # 사이드바: 프로필 내보내기/가져오기
st.markdown("<h1>사주 분석</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#8b77b8; margin-top:-10px; letter-spacing:0.08em; font-size:0.95rem;'>사주팔자 · 궁합 · 재회</p>", unsafe_allow_html=True)
st.markdown("<hr style='border:none;border-top:1px solid #e8e0f8;margin:12px 0 18px 0;'>", unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs(["사주", "궁합", "재회", "달력", "상담"])

def _person_summary(key: str) -> str:
    """접힌 입력칸 제목에 쓸 한 줄 요약: 이름 · 성별 · 양력 1990.1.1 17:45"""
    ss = st.session_state
    name = (ss.get(f"{key}_name") or "").strip()
    parts = [name, ss.get(f"{key}_gender", "남")]
    date = (f"{ss.get(f'{key}_caltype', '양력')} "
            f"{int(ss.get(f'{key}_year', 1990))}.{int(ss.get(f'{key}_month', 1))}.{int(ss.get(f'{key}_day', 1))}")
    if ss.get(f"{key}_notime"):
        date += " 시간 모름"
    else:
        raw = (ss.get(f"{key}_time_raw") or "").strip()
        parsed = _parse_time(raw) if raw else None
        if parsed:
            date += f" {parsed[0]}:{parsed[1]:02d}"
    parts.append(date)
    return " · ".join(p for p in parts if p)


def _input_expander(res_key: str, idle_label: str):
    """입력칸 묶음. 결과가 없으면 펼쳐 두고, 분석이 끝나면 요약 한 줄로 접는다.
    (제목이 바뀌면 새 expander 로 취급돼 접힘 상태가 다시 적용됨 — 재분석 때는 보이지 않는 문자로 제목을 바꿈)"""
    res = st.session_state.get(res_key)
    if not res:
        return st.expander(idle_label, expanded=True)
    seq = st.session_state.get(f"_{res_key}_seq", 0)
    label = f"{res.get('summary') or idle_label}  ·  수정" + ("​" if seq % 2 else "")
    return st.expander(label, expanded=False)


def _calc_error_text(e: Exception) -> str:
    if isinstance(e, InputError):
        return str(e)
    print(f"[saju] calc error: {e!r}", file=sys.stderr)
    return "계산 중 문제가 생겼어요. 입력값을 확인하고 다시 시도해주세요."


def _store_result(res_key: str, result, error, keep_old: bool = False):
    """분석 결과(또는 오류)를 저장한다. 버튼의 on_click 안에서 호출할 것.
    on_click 은 화면을 그리기 전에 실행되므로, 화면은 결과가 들어간 상태로 한 번만 그려진다.
    (예전엔 st.rerun 으로 다시 그렸는데, 그때 아직 안 그려진 다른 탭의 입력값이 지워졌음)"""
    if result is not None:
        st.session_state[res_key] = result
        st.session_state[f"_{res_key}_seq"] = st.session_state.get(f"_{res_key}_seq", 0) + 1
    elif not keep_old:
        st.session_state.pop(res_key, None)
    if error:
        st.session_state[f"_{res_key}_err"] = error


def _show_pending_error(res_key: str):
    err = st.session_state.pop(f"_{res_key}_err", None)
    if err:
        st.error(err)


# ── 탭 1: 사주 ────────────────────────────────────────────────
def _submit_saju():
    """'사주 분석하기' 버튼의 on_click."""
    s_name = st.session_state.get("s_name", "").strip()
    if not s_name:
        _store_result('saju_res', None, "이름을 입력해주세요.", keep_old=True)
        return
    _new, _err = None, None
    try:
        s_gender = st.session_state.get("s_gender", "남")
        sy, sm, sd, s_hour, s_minute, _no, cal_lbl, s_off = _resolve_date("s")
        pillars, corr_dt, corrections = _calc_saju("s", sy, sm, sd, s_hour, s_minute, _no, s_off)
        _rel_raw = st.session_state.get("s_relstatus", "솔로")
        _rel = '기혼' if '기혼' in _rel_raw else _rel_raw
        _new = dict(
            name=s_name, pillars=pillars, corr_dt=corr_dt,
            corrections=corrections, gender=s_gender, year=sy,
            no_time=_no, cal_label=cal_lbl, rel_status=_rel,
            summary=_person_summary("s"),
        )
    except Exception as e:
        _err = _calc_error_text(e)
    _store_result('saju_res', _new, _err)


with tab1:
    with _input_expander('saju_res', "입력 정보"):
        _profile_bar("s")
        with st.form("saju_form"):
            person_form("s", "")
            st.form_submit_button("사주 분석하기", width="stretch", type="primary", on_click=_submit_saju)

    _show_pending_error('saju_res')
    if 'saju_res' in st.session_state:
        r = st.session_state['saju_res']
        render_saju_card(r['name'], r['pillars'], r['corr_dt'], r['corrections'],
                         r['gender'], r['year'], no_time=r['no_time'], cal_label=r.get('cal_label','양력'),
                         rel_status=r.get('rel_status','솔로'))

def _render_gunghap_visual(r):
    """궁합 결과 시각 요약 카드 (점수 카드 아래, 해설 위)"""
    rel    = r['rel']
    score  = r['score']
    na, nb = r['na'], r['nb']
    reasons = r.get('reasons', [])

    hap_list  = rel.get('합',[]) + rel.get('삼합',[]) + rel.get('방합',[]) + rel.get('천간합',[])
    neg_list  = rel.get('충',[]) + rel.get('원진',[]) + rel.get('형',[]) + rel.get('파',[]) + rel.get('해',[]) + rel.get('천간충',[])
    ilji_hap  = any('일지합' in rs for rs in reasons)
    # 근거 문장은 "[배우자성 +N] 가진사람이 상대의 배우자성(오행)을 …" 꼴. '조금 가짐'(약한 가점)은 끌림·보완으로 치지 않는다
    bae_a     = any(rs.startswith('[배우자성') and f'] {nb}' in rs and '조금' not in rs for rs in reasons)
    bae_b     = any(rs.startswith('[배우자성') and f'] {na}' in rs and '조금' not in rs for rs in reasons)
    bae_both  = bae_a and bae_b
    yong_comp = any('용신보완' in rs and '조금' not in rs for rs in reasons)
    oh_comp   = any('오행보완' in rs for rs in reasons)

    # ── 영역별 상성 4칸 (합·충 목록은 위쪽 '잘 맞는 점 / 부딪히는 점'으로 옮김) ──
    # 합과 충이 같이 있으면 보통, 일지가 충·원진이면 끌림은 한 단계 낮춤, 장기 상성은 세 글자가 다 모인 삼합·방합이나 뚜렷한 용신 보완만 '좋음'
    _ilji_bad = any(rs.startswith(('[일지충', '[일지원진')) for rs in reasons)
    _full_hap = [h for h in rel.get('삼합', []) + rel.get('방합', []) if '반' not in h]
    if rel.get('천간합') and rel.get('천간충'):
        comm_ok = None
    else:
        comm_ok = True if rel.get('천간합') else ('warn' if rel.get('천간충') else None)
    if ilji_hap or (bae_both and not _ilji_bad):
        pull_ok = True
    elif _ilji_bad:
        pull_ok = None if (bae_a or bae_b) else 'warn'
    else:
        pull_ok = True if (bae_a or bae_b) else None
    long_ok   = True if ((_full_hap or yong_comp) and score >= 50) else None
    risk_cnt  = len(neg_list)
    risk_ok   = None if risk_cnt == 0 else ('warn' if risk_cnt <= 2 else False)
    _BADGE = {'good': ('#f0fdf4', '#166534'), 'warn': ('#fef2f2', '#b91c1c'), 'mid': ('#f3efff', '#6b5b95')}

    def _kind(v):
        return ('good', '좋음') if v is True else (('warn', '주의') if v == 'warn' else ('mid', '보통'))

    def _cell(title, kind, label, desc):
        bg, fg = _BADGE[kind]
        return (
            f'<div style="background:#fff;border:1px solid #e3dcf5;border-radius:10px;padding:10px 8px;text-align:center;">'
            f'<div style="font-size:0.8rem;font-weight:700;color:#2d2250;">{title}</div>'
            f'<div style="margin:6px 0 4px;"><span style="background:{bg};color:{fg};font-size:0.78rem;'
            f'font-weight:700;border-radius:6px;padding:2px 10px;">{label}</span></div>'
            f'<div style="font-size:0.72rem;color:#8b77b8;">{desc}</div></div>'
        )

    _risk = ('good', '낮음') if risk_cnt == 0 else (('warn', '주의') if risk_cnt <= 2 else ('warn', '높음'))
    _cells = (
        _cell('소통 상성', *_kind(comm_ok), '천간 합·충 기준')
        + _cell('끌림·인연', *_kind(pull_ok), '일지합·배우자성 기준')
        + _cell('장기 상성', *_kind(long_ok), '삼합·용신 보완 기준')
        + _cell('갈등 위험', *_risk, f'부딪히는 요소 {risk_cnt}개')
    )
    st.markdown('<div class="sec-header">영역별 상성</div>', unsafe_allow_html=True)
    st.markdown(
        '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;">'
        + _cells + '</div>', unsafe_allow_html=True)

    # ── 레이더 차트 ──
    def _val(v):
        if v is True:     return 5.0
        if v == 'warn':   return 3.0
        if v is False:    return 1.0
        return 2.5
    _r_comm  = _val(comm_ok)
    _r_pull  = _val(pull_ok)
    _r_long  = _val(long_ok)
    _r_stab  = 5.0 - (_val(risk_ok) - 1.0) * 0.8 if risk_ok is not None else 4.5
    _r_total = min(5.0, max(1.0, (score - 50) / 10.0))
    _radar_vals   = [_r_comm, _r_pull, _r_long, _r_stab, _r_total]
    _radar_labels = ['소통', '끌림', '장기', '안정', '종합']
    _fig = go.Figure(data=go.Scatterpolar(
        r=_radar_vals + [_radar_vals[0]],
        theta=_radar_labels + [_radar_labels[0]],
        fill='toself',
        fillcolor='rgba(139,119,184,0.25)',
        line=dict(color='#8b77b8', width=2.5),
        marker=dict(size=6, color='#8b77b8'),
    ))
    _fig.update_layout(
        polar=dict(
            radialaxis=dict(range=[0, 5], visible=True, showticklabels=False, gridcolor='#e5e7eb'),
            angularaxis=dict(tickfont=dict(size=13, color='#374151'), gridcolor='#e5e7eb'),
            bgcolor='rgba(0,0,0,0)',
        ),
        showlegend=False,
        margin=dict(l=40, r=40, t=30, b=30),
        height=300,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
    )
    st.plotly_chart(_fig, width="stretch")

# ── 궁합·재회 공통 도구 ───────────────────────────────────────
import re as _re
import html as _html

_REASON_RE = _re.compile(r'^\[(.+?)\s*([+-]\d+)\]\s*(.*)$')


def _split_reasons(reasons):
    """'[삼합 +10] 사유축 삼합(금)' → (라벨, 점수, 설명). 형식이 다르면 점수 0."""
    out = []
    for rs in reasons or []:
        s = str(rs).strip()
        m = _REASON_RE.match(s)
        if m:
            out.append((m.group(1).strip(), int(m.group(2)), m.group(3).strip()))
        elif s:
            out.append(('', 0, s))
    return out


def _reason_rows(items, cls):
    rows = ''
    for lbl, sc, desc in items:
        tag = f'{_html.escape(lbl)} {sc:+d}' if sc else (_html.escape(lbl) or '참고')
        rows += (f'<div class="kp"><span class="kp-tag {cls}">{tag}</span>'
                 f'<span>{_html.escape(desc or lbl)}</span></div>')
    return rows


def _render_key_points(reasons, top=3, pos_label="잘 맞는 점", neg_label="부딪히는 점"):
    """점수 근거 중 영향이 큰 것만 골라 '잘 맞는 점 / 부딪히는 점' 두 칸으로."""
    items = _split_reasons(reasons)
    pos = sorted((x for x in items if x[1] > 0), key=lambda x: -x[1])
    neg = sorted((x for x in items if x[1] < 0), key=lambda x: x[1])
    if not pos and not neg:
        return
    _none = '<div class="kp" style="color:#8b77b8;">해당 없음</div>'
    c1, c2 = st.columns(2)
    c1.markdown(
        f'<div class="card"><div class="card-lbl">{pos_label} · {len(pos)}개 (합계 {sum(x[1] for x in pos):+d})</div>'
        f'{_reason_rows(pos[:top], "good") or _none}</div>', unsafe_allow_html=True)
    c2.markdown(
        f'<div class="card"><div class="card-lbl">{neg_label} · {len(neg)}개 (합계 {sum(x[1] for x in neg):+d})</div>'
        f'{_reason_rows(neg[:top], "warn") or _none}</div>', unsafe_allow_html=True)


def _render_reason_groups(reasons, label="점수 근거 전체 보기"):
    items = _split_reasons(reasons)
    if not items:
        return
    with st.expander(label, expanded=False):
        for title, cls, lst in (
            ("더한 점수", "good", [x for x in items if x[1] > 0]),
            ("뺀 점수", "warn", [x for x in items if x[1] < 0]),
            ("참고", "", [x for x in items if x[1] == 0]),
        ):
            if lst:
                st.markdown(f'<div class="card-lbl" style="margin-top:8px;">{title}</div>{_reason_rows(lst, cls)}',
                            unsafe_allow_html=True)


def _rel_status_of(key: str) -> str:
    raw = st.session_state.get(f"{key}_relstatus", "솔로")
    return '기혼' if '기혼' in raw else raw


def _render_pair_saju(people, key):
    """두 사람 사주: 요약 카드 두 장을 나란히 보여주고, 고른 한 사람만 자세히 펼친다."""
    st.markdown('<div class="sec-header">두 사람 사주</div>', unsafe_allow_html=True)
    for col, p in zip(st.columns(2), people):
        with col:
            render_saju_card(p['name'], p['pillars'], p['corr_dt'], p['corrections'], p['gender'], p['year'],
                             no_time=p['no_time'], cal_label=p['cal_label'], card_id=p['card_id'], compact=True)
    _labels = ["접어두기", f"{people[0]['name']}님", f"{people[1]['name']}님"]
    pick = st.radio("사주 자세히 보기", [0, 1, 2], format_func=lambda i: _labels[i], horizontal=True, key=key)
    if pick:
        p = people[pick - 1]
        render_saju_card(p['name'], p['pillars'], p['corr_dt'], p['corrections'], p['gender'], p['year'],
                         no_time=p['no_time'], cal_label=p['cal_label'], card_id=p['card_id'],
                         rel_status=p.get('rel_status', '솔로'), skip_summary=True)


# ── 탭 2: 궁합 ────────────────────────────────────────────────
_PERSON_FIELDS = ("name", "gender", "relstatus", "caltype", "isleap", "year", "month", "day",
                  "time_raw", "notime", "city", "yajasi")

def _carry_person(src: str, dst: str):
    """사주 탭에서 분석한 사람을 궁합·재회 탭 첫 번째 칸에 미리 채움.
    세션당 한 번, 그리고 그 칸이 비어 있을 때만."""
    flag = f"_{dst}_carried"
    if st.session_state.get(flag) or 'saju_res' not in st.session_state:
        return
    if str(st.session_state.get(f"{dst}_name", "")).strip():
        st.session_state[flag] = True
        return
    for f in _PERSON_FIELDS:
        if f"{src}_{f}" in st.session_state:
            st.session_state[f"{dst}_{f}"] = st.session_state[f"{src}_{f}"]
    st.session_state[flag] = True

def _render_gunghap_sides(r):
    """관계 점수 아래에 각자 입장 점수 두 칸. 같은 두 사람이라도 누구에게는 필요한 사주, 누구에게는 덜 맞는 사주일 수 있다."""
    sd = r.get('sides')
    if not sd:
        return
    import re as _re2
    na, nb = r['na'], r['nb']

    def _items(lst):
        if not lst:
            return '<div style="font-size:0.78rem;color:#8b77b8;">상대에게서 특별히 받는 영향이 없어요.</div>'
        out = []
        for t in lst:
            m = _re2.match(r'\[(.+?) ([+-]\d+)\] (.*)', t)
            lbl, pts, body = (m.group(1), m.group(2), m.group(3)) if m else ('', '', t)
            body = body.split(' — ')[0]
            col = '#166534' if pts.startswith('+') else '#b91c1c'
            out.append(f'<div style="font-size:0.78rem;color:#374151;margin:3px 0;line-height:1.45;">'
                       f'<b style="color:{col};">{_html.escape(lbl)} {pts}</b> {_html.escape(body)}</div>')
        return ''.join(out)

    def _card(who, other, sc, lst):
        col = "#15803d" if sc >= 70 else ("#6d28d9" if sc >= 50 else "#b91c1c")
        return (f'<div style="background:#fff;border:1px solid #e3dcf5;border-radius:12px;padding:12px 14px;">'
                f'<div style="font-size:0.8rem;color:#8b77b8;font-weight:700;">{_html.escape(who)}님 입장</div>'
                f'<div style="font-size:1.6rem;font-weight:800;color:{col};margin:2px 0 6px;">{sc}점</div>'
                f'<div style="font-size:0.74rem;color:#8b77b8;margin-bottom:2px;">{_html.escape(other)}님에게서 받는 영향</div>'
                f'{_items(lst)}</div>')

    diff = sd['a'] - sd['b']
    if abs(diff) >= 6:
        more, less = (na, nb) if diff > 0 else (nb, na)
        note = (f'{more}님에게 더 잘 맞는 관계예요. {more}님은 {less}님에게서 필요한 기운을 더 많이 얻고, '
                f'{less}님은 얻는 게 적거나 부담이 더 큰 쪽이에요.')
    else:
        note = '서로 주고받는 영향이 비슷한 관계예요.'
    st.markdown(
        '<div style="font-size:0.85rem;font-weight:700;color:#4c1d95;margin:14px 0 6px;">입장별 점수</div>'
        '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:8px;">'
        + _card(na, nb, sd['a'], sd['recv_a']) + _card(nb, na, sd['b'], sd['recv_b']) + '</div>'
        f'<div style="font-size:0.8rem;color:#6b5b95;margin:8px 0 4px;">{_html.escape(note)} '
        '위 점수(관계 점수)는 두 사람 사이의 합·충 등을 본 것이라 누가 물어도 같고, 입장별 점수는 각자가 상대에게서 받는 좋은 영향(용신·귀인 등)과 '
        '부담(기신·일간 누름)을 더 반영한 점수예요.</div>',
        unsafe_allow_html=True)


def _submit_gunghap():
    """'궁합 분석하기' 버튼의 on_click."""
    na = st.session_state.get("ga_name", "").strip()
    nb = st.session_state.get("gb_name", "").strip()
    if not na or not nb:
        _store_result('gunghap_res', None, "두 분의 이름을 모두 입력해주세요.", keep_old=True)
        return
    _new, _err = None, None
    try:
        ga = st.session_state.get("ga_gender", "남")
        gb = st.session_state.get("gb_gender", "여")
        ya, ma, da, ha, mna, no_a, cal_a, off_a = _resolve_date("ga")
        yb, mb, db, hb, mnb, no_b, cal_b, off_b = _resolve_date("gb")
        chosen_label = st.session_state.get("g_rel_label", "연인")
        rel_type = REL_OPTIONS.get(chosen_label, "인연")
        is_male_a = (ga == "남"); is_male_b = (gb == "남")

        pa, corr_a, corr_list_a = _calc_saju("ga", ya, ma, da, ha, mna, no_a, off_a)
        pb, corr_b, corr_list_b = _calc_saju("gb", yb, mb, db, hb, mnb, no_b, off_b)
        score, reasons, rel, sides = _score_gunghap_typed(pa, pb, na, nb, rel_type, is_male_a, is_male_b, detail=True)
        _gyear = int(st.session_state.get("g_sewoon_year", datetime.now(_KST).year))
        narr_text = _analyze_gunghap_typed(pa, pb, na, nb, score, rel, reasons, rel_type, is_male_a, is_male_b, year=_gyear)
        _new = dict(
            na=na, nb=nb, pa=pa, pb=pb,
            corr_a=corr_a, corr_b=corr_b, corr_list_a=corr_list_a, corr_list_b=corr_list_b,
            ga=ga, gb=gb, ya=ya, yb=yb,
            score=score, reasons=reasons, rel=rel, rel_type=rel_type, sides=sides,
            chosen_label=chosen_label, narr_text=narr_text,
            no_a=no_a, no_b=no_b, cal_a=cal_a, cal_b=cal_b,
            rel_a=_rel_status_of("ga"), rel_b=_rel_status_of("gb"),
            summary=f"{na} × {nb} · {chosen_label}",
        )
    except Exception as e:
        _err = _calc_error_text(e)
    _store_result('gunghap_res', _new, _err)


with tab2:
    _carry_person("s", "ga")
    with _input_expander('gunghap_res', "두 사람 정보 입력"):
        _pc1, _pc2 = st.columns(2)
        with _pc1:
            _profile_bar("ga")
        with _pc2:
            _profile_bar("gb")
        with st.form("gunghap_form"):
            rel_label = st.selectbox("두 분의 관계", list(REL_OPTIONS.keys()), index=0, key="g_rel_label")
            _gy_now = datetime.now(_KST)
            st.selectbox("관계 운을 볼 해", [_gy_now.year, _gy_now.year + 1],
                         index=1 if _gy_now.month >= 11 else 0, key="g_sewoon_year",
                         format_func=lambda y: f"{y}년")
            c1, c2 = st.columns(2)
            with c1:
                person_form("ga", "첫 번째 분", narrow=True)
            with c2:
                person_form("gb", "두 번째 분", default_gender="여", narrow=True)
            st.form_submit_button("궁합 분석하기", width="stretch", type="primary", on_click=_submit_gunghap)

    _show_pending_error('gunghap_res')
    if 'gunghap_res' in st.session_state:
        r = st.session_state['gunghap_res']
        grades = GRADE_LABELS.get(r['rel_type'], GRADE_LABELS['친구'])
        gi = min(4, r['score'] // 20)
        grade_color = "#15803d" if r['score'] >= 70 else ("#6d28d9" if r['score'] >= 50 else "#b91c1c")
        st.markdown(
            f'<div class="score-card" style="background:{grade_color};">'
            f'<div class="score-num">{r["score"]}점</div>'
            f'<div class="score-label">{_html.escape(r["na"])} × {_html.escape(r["nb"])}  |  {r["chosen_label"]}  |  {grades[gi]}</div>'
            f'</div>', unsafe_allow_html=True,
        )
        if r['rel_type'] == '전연인':
            st.caption("재회 탭과 같은 기준의 점수예요. 차단 여부를 반영한 점수와 재회 시기는 재회 탭에서 볼 수 있어요.")
        _render_gunghap_sides(r)
        _render_key_points(r['reasons'])
        _render_gunghap_visual(r)
        _narr(r['narr_text'])
        _render_reason_groups(r['reasons'])
        with st.expander("해설 텍스트 복사", expanded=False):
            _sd = r.get('sides')
            _sd_line = (f"  ({r['na']} 입장 {_sd['a']}점 · {r['nb']} 입장 {_sd['b']}점)" if _sd else '')
            st.code(f"{r['na']} × {r['nb']}  {r['chosen_label']}  관계 {r['score']}점{_sd_line}\n\n{r['narr_text']}",
                    language=None, wrap_lines=True)
        _render_pair_saju([
            dict(name=r['na'], pillars=r['pa'], corr_dt=r['corr_a'], corrections=r['corr_list_a'], gender=r['ga'],
                 year=r['ya'], no_time=r['no_a'], cal_label=r.get('cal_a', '양력'), card_id="ga",
                 rel_status=r.get('rel_a', '솔로')),
            dict(name=r['nb'], pillars=r['pb'], corr_dt=r['corr_b'], corrections=r['corr_list_b'], gender=r['gb'],
                 year=r['yb'], no_time=r['no_b'], cal_label=r.get('cal_b', '양력'), card_id="gb",
                 rel_status=r.get('rel_b', '솔로')),
        ], key="g_detail")

# ── 탭 3: 재회 ────────────────────────────────────────────────
_JAEHOE_TITLES = (
    (75, "재회 기운이 강하게 감지돼요"),
    (58, "재회의 씨앗이 싹트는 시기예요"),
    (42, "각자의 성장이 먼저인 시기예요"),
    (0,  "운의 흐름이 다른 방향을 가리켜요"),
)
# 재회 해설(소제목 15개 안팎)을 주제별로 묶는 기준 — 소제목에 이 말이 들어 있으면 그 묶음으로
_JAEHOE_GROUPS = (
    ("가능성",    ("재회 가능성", "점검해야 할 신호", "재회 후 관계 전망")),
    ("시기",      ("대운", "세운", "재회 적기", "최적 타이밍")),
    ("다가가기",  ("지금 상대방", "연락 전략", "재회를 위한 조언")),
    ("관계 진단", ("인연 구조", "배우자궁", "이별 원인", "신살")),
    ("마음 정리", ("내려놓는",)),
)


def _split_jaehoe_text(text: str) -> dict:
    """재회 해설을 소제목(###) 단위로 잘라 주제별로 묶는다. 어디에도 안 맞는 부분은 첫 묶음에 둔다."""
    groups = {g: [] for g, _ in _JAEHOE_GROUPS}
    for part in _re.split(r'\n(?=\s*### )', text or ''):
        head = part.strip().split('\n', 1)[0]
        target = _JAEHOE_GROUPS[0][0]
        if head.startswith('### '):
            title = head[4:].split('|')[0]
            for g, keys in _JAEHOE_GROUPS:
                if any(k in title for k in keys):
                    target = g
                    break
        groups[target].append(part)
    return groups


def _submit_jaehoe():
    """'재회 가능성 분석하기' 버튼의 on_click."""
    ja_name = st.session_state.get("ja_name", "").strip()
    jb_name = st.session_state.get("jb_name", "").strip()
    if not ja_name or not jb_name:
        _store_result('jaehoe_res', None, "두 분의 이름을 모두 입력해주세요.", keep_old=True)
        return
    _new, _err = None, None
    try:
        from saju import analyze_jaehoe, JAEHOE_BLOCKED_PENALTY
        jga = st.session_state.get("ja_gender", "남")
        jgb = st.session_state.get("jb_gender", "여")
        jya, jma, jda, jha, jmna, jno_a, jcal_a, joff_a = _resolve_date("ja")
        jyb, jmb, jdb, jhb, jmnb, jno_b, jcal_b, joff_b = _resolve_date("jb")
        blocked = bool(st.session_state.get("jaehoe_blocked", False))

        jpa, jcorr_a, jcorr_list_a = _calc_saju("ja", jya, jma, jda, jha, jmna, jno_a, joff_a)
        jpb, jcorr_b, jcorr_list_b = _calc_saju("jb", jyb, jmb, jdb, jhb, jmnb, jno_b, joff_b)
        jga_male = (jga == '남'); jgb_male = (jgb == '남')
        score_raw, reasons_j, rel_j = 재회운_분석(jpa, jpb, ja_name, jb_name, jga_male, jgb_male)
        jdw_a = get_daewoon(jpa, jcorr_a, jga_male)
        jdw_b = get_daewoon(jpb, jcorr_b, jgb_male)
        jaehoe_text = analyze_jaehoe(
            jpa, jpb, ja_name, jb_name, score_raw, reasons_j, rel_j,
            dw_a=jdw_a, is_male_a=jga_male, dw_b=jdw_b, is_male_b=jgb_male,
            is_blocked=blocked,
        )
        # 해설은 차단 상태면 점수를 깎아서 쓴다 — 화면의 점수·근거도 같은 값으로 맞춘다
        score_j = score_raw
        reasons_j = list(reasons_j)
        if blocked:
            score_j = max(0, score_raw - JAEHOE_BLOCKED_PENALTY)
            reasons_j.append(f"[차단 상태 -{JAEHOE_BLOCKED_PENALTY}] 상대방이 연락을 차단한 상태")
        _new = dict(
            ja_name=ja_name, jb_name=jb_name,
            jpa=jpa, jpb=jpb, jcorr_a=jcorr_a, jcorr_b=jcorr_b,
            jcorr_list_a=jcorr_list_a, jcorr_list_b=jcorr_list_b,
            jga=jga, jgb=jgb, jya=jya, jyb=jyb,
            score_j=score_j, reasons_j=reasons_j, jaehoe_text=jaehoe_text,
            no_a=jno_a, no_b=jno_b, cal_a=jcal_a, cal_b=jcal_b,
            blocked=blocked,
            rel_a=_rel_status_of("ja"), rel_b=_rel_status_of("jb"),
            summary=f"{ja_name} × {jb_name} · 재회" + (" · 차단 상태" if blocked else ""),
        )
    except Exception as e:
        _err = _calc_error_text(e)
    _store_result('jaehoe_res', _new, _err)


with tab3:
    _carry_person("s", "ja")
    with _input_expander('jaehoe_res', "두 사람 정보 입력"):
        _jc1, _jc2 = st.columns(2)
        with _jc1:
            _profile_bar("ja")
        with _jc2:
            _profile_bar("jb")
        with st.form("jaehoe_form"):
            c1, c2 = st.columns(2)
            with c1:
                person_form("ja", "나", narrow=True)
            with c2:
                person_form("jb", "상대방", default_gender="여", narrow=True)
            st.checkbox("상대방이 나를 차단한 상태예요", key="jaehoe_blocked")
            st.form_submit_button("재회 가능성 분석하기", width="stretch", type="primary", on_click=_submit_jaehoe)

    _show_pending_error('jaehoe_res')
    if 'jaehoe_res' in st.session_state:
        r = st.session_state['jaehoe_res']
        jtitle = next(t for thresh, t in _JAEHOE_TITLES if r['score_j'] >= thresh)
        jcolor = "#15803d" if r['score_j'] >= 58 else ("#6d28d9" if r['score_j'] >= 42 else "#b91c1c")
        _jnote = "  |  차단 상태 반영" if r.get('blocked') else ""
        st.markdown(
            f'<div class="score-card" style="background:{jcolor};">'
            f'<div class="score-num">{r["score_j"]}점</div>'
            f'<div class="score-label">{_html.escape(r["ja_name"])} × {_html.escape(r["jb_name"])}  |  {jtitle}{_jnote}</div>'
            f'</div>', unsafe_allow_html=True,
        )
        _render_key_points(r['reasons_j'], pos_label="재회에 힘이 되는 점", neg_label="걸림돌이 되는 점")
        _jsecs = _split_jaehoe_text(r['jaehoe_text'])
        for _jt, (_jg, _) in zip(st.tabs([g for g, _ in _JAEHOE_GROUPS]), _JAEHOE_GROUPS):
            with _jt:
                if _jsecs[_jg]:
                    _narr('\n'.join(_jsecs[_jg]))
                else:
                    st.caption("해당 내용이 없어요.")
        _render_reason_groups(r['reasons_j'])
        with st.expander("해설 텍스트 복사", expanded=False):
            st.code(f"{r['ja_name']} × {r['jb_name']}  재회 {r['score_j']}점\n\n{r['jaehoe_text']}",
                    language=None, wrap_lines=True)
        _render_pair_saju([
            dict(name=r['ja_name'], pillars=r['jpa'], corr_dt=r['jcorr_a'], corrections=r['jcorr_list_a'], gender=r['jga'],
                 year=r['jya'], no_time=r['no_a'], cal_label=r.get('cal_a', '양력'), card_id="ja",
                 rel_status=r.get('rel_a', '솔로')),
            dict(name=r['jb_name'], pillars=r['jpb'], corr_dt=r['jcorr_b'], corrections=r['jcorr_list_b'], gender=r['jgb'],
                 year=r['jyb'], no_time=r['no_b'], cal_label=r.get('cal_b', '양력'), card_id="jb",
                 rel_status=r.get('rel_b', '솔로')),
        ], key="j_detail")

# ── 탭 4: 일진 달력 ───────────────────────────────────────────
with tab4:
    st.markdown('<div class="sec-header">일진(日辰) 달력</div>', unsafe_allow_html=True)

    _now = datetime.now(_KST)
    c1, c2, c3 = st.columns([2, 2, 4])
    with c1:
        cal_year = int(st.number_input("년도", 2000, 2050, _now.year, key="cal_year"))
    with c2:
        cal_month = int(st.number_input("월", 1, 12, _now.month, key="cal_month"))
    with c3:
        has_saju = 'saju_res' in st.session_state
        saju_name = st.session_state['saju_res']['name'] if has_saju else ''
        label = f"내 사주 기준 길흉 표시" + (f" ({saju_name})" if saju_name else '') + ('' if has_saju else ' (사주 탭에서 먼저 분석하세요)')
        # 사주 분석 전에 이 탭이 먼저 그려지면 값이 '꺼짐'으로 굳어버리던 문제 —
        # 사주가 생긴 뒤 처음 한 번만 자동으로 켜고, 그다음부터는 사용자가 고른 대로 둠
        st.session_state.setdefault('cal_use_personal', False)
        if has_saju and not st.session_state.get('_cal_personal_init'):
            st.session_state['cal_use_personal'] = True
            st.session_state['_cal_personal_init'] = True
        use_personal = st.checkbox(
            label,
            key="cal_use_personal",
            disabled=not has_saju,
        )

    cal_pillars = st.session_state['saju_res']['pillars'] if (use_personal and has_saju) else None

    _render_ilchin_calendar(cal_year, cal_month, cal_pillars)

    st.divider()
    st.markdown('<div class="sec-header">날짜별 상세 분석</div>', unsafe_allow_html=True)

    max_day = _cal_mod.monthrange(cal_year, cal_month)[1]
    sel_day = int(st.number_input(
        "날짜 선택", 1, max_day,
        min(_now.day, max_day) if (cal_year == _now.year and cal_month == _now.month) else 1,
        key="cal_sel_day",
    ))

    # 날짜칸 최대값이 그 달 날수로 제한돼 있지만, 혹시 넘는 값이 들어와도 그 달 마지막 날로 맞춘다
    # (예전엔 st.stop()으로 멈춰서 아래 상담 탭까지 그려지지 않았다)
    sel_day = max(1, min(sel_day, max_day))
    dg_d, dj_d = get_ilchin(cal_year, cal_month, sel_day)

    col_a, col_b = st.columns([1, 3])
    with col_a:
        try:
            _lc = KoreanLunarCalendar()
            _lc.setSolarDate(cal_year, cal_month, sel_day)
            _lunar_d = ('윤' if _lc.isIntercalation else '') + f'{_lc.lunarMonth}월 {_lc.lunarDay}일'
        except Exception:
            _lunar_d = ''
        st.markdown(
            f'<div style="background:linear-gradient(135deg,#f5f0ff,#ede9fe);'
            f'border:1px solid #c4b5fd;border-radius:14px;padding:22px 10px;text-align:center;'
            f'box-shadow:0 2px 12px rgba(109,40,217,0.1);">'
            f'<div style="font-size:2.4rem;font-weight:800;background:linear-gradient(135deg,#6d28d9,#a855f7);'
            f'-webkit-background-clip:text;-webkit-text-fill-color:transparent;">{CHEONGAN[dg_d]}{JIJI[dj_d]}</div>'
            f'<div style="font-size:1.5rem;margin:6px 0;">{_JIJI_EMOJI[dj_d]} {ANIMALS[dj_d]}</div>'
            f'<div style="font-size:0.82rem;color:#7c5cb8;">{OHAENG_G[dg_d]} · {OHAENG_J[dj_d]}</div>'
            f'<div style="font-size:0.76rem;color:#9d7cc8;margin-top:6px;">음력 {_lunar_d}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with col_b:
        if cal_pillars:
            st.markdown(_md(analyze_ilchin_day(cal_pillars, cal_year, cal_month, sel_day)))
        else:
            st.markdown(analyze_ilchin_basic(cal_year, cal_month, sel_day))


# ── 탭 5: 고민 상담 ─────────────────────────────────────────────────────────
with tab5:
    # 사이드바에 API 키 입력
    with st.sidebar:
        st.markdown("---")
        st.markdown(
            '<div style="font-size:0.8rem;font-weight:700;color:#6d28d9;margin-bottom:4px;">💭 고민 상담 설정</div>',
            unsafe_allow_html=True,
        )
        _gkey_in = st.text_input(
            "Gemini API 키",
            value=st.session_state.get("_gemini_api_key", ""),
            type="password",
            key="_gemini_key_input",
            placeholder="AIza...",
            help="aistudio.google.com 에서 무료 발급",
        )
        if _gkey_in:
            st.session_state["_gemini_api_key"] = _gkey_in

    if 'saju_res' not in st.session_state:
        st.info("먼저 🔮 사주 보기 탭에서 사주를 분석해주세요.")
    else:
        r5 = st.session_state['saju_res']
        n5 = r5['name']
        cur5 = datetime.now(_KST).year

        st.markdown(
            f'<div style="font-size:1.1rem;font-weight:800;color:#6d28d9;margin-bottom:2px;">💭 {n5}님 사주 기반 고민 상담</div>',
            unsafe_allow_html=True,
        )
        st.caption("사주 데이터를 자동으로 불러와 Gemini AI가 맞춤 답변을 드려요.")

        # 연도 선택
        _cy5 = st.select_slider(
            "기준 연도",
            options=list(range(cur5 - 2, cur5 + 6)),
            value=cur5,
            key="concern_year_sel",
        )

        # 사주 컨텍스트 미리보기
        _ctx5 = _build_saju_ctx(r5, _cy5)
        with st.expander(f"📋 {n5}님 사주 정보 (AI에게 전달되는 내용)", expanded=False):
            st.code(_ctx5, language=None)

        # API 키 없으면 안내
        _has_key = st.session_state.get("_gemini_api_key", "") or _secret_gemini_key()
        if not _has_key:
            import os, re as _re2
            _sp2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.streamlit', 'secrets.toml')
            try:
                with open(_sp2, 'r', encoding='utf-8') as _f2:
                    _m2 = _re2.search(r'^GEMINI_API_KEY\s*=\s*"([^"]+)"', _f2.read(), _re2.MULTILINE)
                if _m2:
                    _has_key = _m2.group(1)
            except Exception:
                pass
        if not _has_key:
            st.warning("사이드바에 Gemini API 키를 입력하면 상담이 시작돼요.\n\n👉 [Google AI Studio](https://aistudio.google.com/app/apikey)에서 무료 발급 (구글 계정 필요)")

        # 채팅 히스토리
        _hist_key = f"concern_hist_{n5}"
        if _hist_key not in st.session_state:
            st.session_state[_hist_key] = []

        for _msg5 in st.session_state[_hist_key]:
            with st.chat_message(_msg5['role']):
                st.markdown(_msg5['content'])

        if _concern5 := st.chat_input(f"{n5}님의 고민을 입력하세요... (예: 이직 제안받았어요, 투자해도 될까요?)"):
            st.session_state[_hist_key].append({'role': 'user', 'content': _concern5})
            with st.chat_message('user'):
                st.markdown(_concern5)
            with st.chat_message('assistant'):
                with st.spinner('사주를 풀어드리는 중...'):
                    _ans5 = _ask_gemini(_concern5, _ctx5, history=st.session_state[_hist_key])
                st.markdown(_ans5)
            if _ans5.startswith("⚠️"):
                # 실패한 질문·에러는 기록에서 빼서 다음 대화 맥락이 오염되지 않게
                st.session_state[_hist_key].pop()
            else:
                st.session_state[_hist_key].append({'role': 'assistant', 'content': _ans5})

        if st.session_state.get(_hist_key):
            if st.button("🗑️ 대화 초기화", key="clear_concern_hist"):
                st.session_state[_hist_key] = []
                st.rerun()


st.markdown(f'<div class="app-foot">{APP_VERSION}</div>', unsafe_allow_html=True)
