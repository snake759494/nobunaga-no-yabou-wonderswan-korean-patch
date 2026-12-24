# 빌드 방법

글꼴 파일과 원본 ROM은 저장소에 없으므로 아래처럼 준비합니다.

## 준비
- Windows, Python 3.11 이상, `pip install pillow keystone-engine capstone`
- 원본 `Nobunaga no Yabou for WonderSwan (Japan).ws`(README의 해시와 일치)를 저장소 맨 위 폴더에 둡니다.
- `tools/font/`에 `Galmuri7.bdf`, `Galmuri11.bdf`, `Galmuri11-Condensed.bdf`, `Galmuri14.ttf`를 둡니다. 궁서는 Windows의 `batang.ttc`를 씁니다.

## 순서
1. 저장소 맨 위 폴더에서 `python tools/build.py` → `Nobunaga no Yabou for WonderSwan (Korean).ws`를 만듭니다. MD5가 README의 결과 ROM과 같아야 합니다.
2. 차분 파일: `xdelta3 -e -0 -S none -f -s "Nobunaga no Yabou for WonderSwan (Japan).ws" "Nobunaga no Yabou for WonderSwan (Korean).ws" Nobunaga_WS_KO_v1.2.xdelta`

## 파일
- `ko/ui.txt` — 문장과 메뉴(`주소|한국어`), `ko/names.txt` — 무장 이름, `ko/items.txt` — 가보 이름
- `build.py` — 전체 빌드(글꼴·문장 배치·표시 루틴), `gfx.py` — 오프닝 문구·타이틀 자막·엔딩 「끝」
- `ws.py` — BizHawk의 `bizswan.dll`을 창 없이 구동하는 확인용 도구(DLL은 `tools/bizhawk/dll/`에 따로 준비)
- `bot.py` — 자동 플레이 점검(`python tools/build.py debug`로 만든 ROM 사용)
- `linktest.py` — 에뮬레이터 두 대를 가상 케이블로 이어 2인 통신 화면 점검(`python tools/linktest.py 롬.ws 출력폴더`)
- `dec.py`, `v30dis.py` — 원본 문자열 해석, 디스어셈블러
