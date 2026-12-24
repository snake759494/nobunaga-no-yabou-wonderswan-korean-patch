# 노부나가의 야망 for WonderSwan 비공식 한글패치

원더스완 일본판 **노부나가의 야망 (信長の野望 for WonderSwan, 코에이 1999)** 비공식 한국어 패치입니다. 이 저장소에는 제작 도구와 번역, 기술 문서만 있고, 패치 파일(xdelta)은 [Releases](../../releases)에서 받을 수 있습니다. 게임 원본과 일본어 원문은 포함하지 않습니다. 모든 문장은 직접 번역했습니다.

![타이틀](docs/images/01_title.png)

## 게임 소개
『노부나가의 야망 for WonderSwan』은 코에이가 1999년에 발매한 원더스완용 역사 시뮬레이션 게임입니다.

무대는 일본 전국시대입니다. 1560년 「오케하자마 전투」와 1571년 「노부나가 포위망」 두 시나리오 가운데 하나를 고르고, 오다 노부나가나 다케다 신겐 같은 다이묘가 되어 통일을 노립니다.

계절마다 내정으로 땅을 가꾸고 쌀과 무기를 거래하며, 혼인과 동맹으로 뒤를 든든히 한 다음 군사를 일으킵니다. 태풍, 역병, 봉기와 가신의 모반도 대비해야 합니다. 모은 가보는 엔딩 뒤 보물고에 남아 다음 게임에서 꺼내 쓸 수 있습니다.

## 적용 방법
1. 아래 해시와 일치하는 **원본 `Nobunaga no Yabou for WonderSwan (Japan).ws`**를 준비합니다. 1MB 파일이고, 파일명이 달라도 내용이 같으면 됩니다.
   - PowerShell: `Get-FileHash -Algorithm MD5 -LiteralPath '.\Nobunaga no Yabou for WonderSwan (Japan).ws'`
2. xdeltaUI 같은 도구로 원본에 `Nobunaga_WS_KO_v1.2.xdelta`를 적용합니다. (Patch = xdelta, Source File = 원본 ROM, Output File = 새 파일명)
   - 명령줄: `xdelta3 -d -s "Nobunaga no Yabou for WonderSwan (Japan).ws" Nobunaga_WS_KO_v1.2.xdelta "Nobunaga no Yabou for WonderSwan (Korean).ws"`
3. 만들어진 ROM을 원더스완 에뮬레이터에서 실행합니다.

| 항목 | 값 |
| --- | --- |
| 원본 ROM 크기 | 1,048,576 바이트 |
| 원본 ROM CRC32 | `04531734` |
| 원본 ROM MD5 | `d8bb5304f1a68a07e0aca535555171d5` |
| 원본 ROM SHA-1 | `785ebb7528f5268e1a1fc10dffbe95ccf6d39560` |
| 원본 ROM SHA-256 | `097db90ac6d714144c4763a87cba0f0679a248260f3dce9a2e9908dd3169ea30` |
| xdelta 크기 | 33,489 바이트 |
| xdelta SHA-256 | `3d443c631ea09a26e6cf53554c3f795e1058aef8c124a0b79216a5b3ae4a729d` |
| 결과 ROM 크기 | 1,048,576 바이트 |
| 결과 ROM MD5 | `c760adab63db9a5951d14cd428f71f1e` |
| 결과 ROM SHA-256 | `e55cf51c7635cbd9f731529b7bf24e55a346a11e39d1e963df9042eb158fe4c8` |

## 주의
- 원본에서 만든 **상태저장(세이브 스테이트)**은 쓰지 마세요. 게임 안에서 저장한 배터리 세이브는 시나리오 1과 2의 첫해 데이터로 시험했을 때 한글판에서 그대로 이어졌습니다. 만일을 위해 원본 세이브는 따로 복사해 두세요.
- 실기와 플래시 카트리지, 실제 통신 케이블에서는 동작을 확인하지 않았습니다.
- 문장을 조합할 때 카트리지 SRAM 가운데 원본이 쓰지 않는 뒤쪽 영역(16KB 이후)을 씁니다. 32KB SRAM을 지원하는 환경이 필요합니다.
- xdelta는 압축하지 않은 형식(`-0`)입니다(약 33KB).

## 한글화 내용
- 명령 안내, 보고, 외교, 재해, 전투, 결말 문장과 메뉴 전체 (334개 항목)
- 무장 100명의 성과 이름, 가보 32개의 이름
- 능력치, 영지 정보, 전투 화면 표시, 계절과 사건 글자
- 이름과 숫자 뒤 조사(은/는, 이/가, 을/를, 와/과 등)를 받침에 맞게 자동으로 고름
- 그림 글자: 오프닝 문구 「역사 시뮬레이션 게임」, 엔딩 마지막 붓글씨 「끝」을 원본 자리와 크기에 맞춰 다시 그림
- 타이틀: 원본 로고를 가리지 않게 위에 작은 한글 자막 「노부나가의 야망」을 넣음
- 글꼴: 본문 **갈무리7**(8px), 큰 글자 **갈무리14·갈무리11·갈무리11 Condensed**, 「끝」은 **궁서**

## 그대로 둔 것
- 타이틀 로고, KOEI 회사 로고, 제작진 표기, 음악·효과음
- 원본부터 영어인 표시(1 PLAY, 2 PLAY, OPTION, NEW GAME, HIT ANY BUTTON, ON/OFF 등)

## 검증 범위
BizHawk의 원더스완 코어를 화면 없이 구동해 확인했습니다.
- 두 시나리오에서 자동 플레이를 여러 조건으로 돌렸고, 최종판에서 멈춤과 글자 깨짐은 없었습니다.
- 정복, 포로 처우, 다이묘 멸망, 두 시나리오의 통일 엔딩, 보물고 등록과 반출까지 이어지는 흐름을 확인했습니다. **이때 적을 약하게 하고 마지막 한 세력만 남기는 치트를 썼습니다.**
- 진행 중에 보지 못한 일부 문장은 도구로 바로 불러와 화면에 띄워 봤습니다. 배반·모반·밀담처럼 드물게 나오는 문장은 시험용 롬에서 발생 판정을 바꿔 장면을 일으켜 확인했습니다.
- 2인 통신은 에뮬레이터 두 대를 가상 케이블로 이어 확인했습니다. 통신 입출력만 바꾼 시험용 롬으로 2인 대전, 진행 중 참가와 거절, 전쟁대전, 가보 교환, 한쪽이 멸망한 뒤 이어지는 진행을 봤고 멈춤과 글자 깨짐은 없었습니다. **실제 통신 케이블로 확인한 것은 아닙니다.**
- 저장하고 껐다 켠 뒤 불러와 이어지는 것을 확인했습니다. 세이브 메모리에 무작위 값이 들어 있는 상태로 처음 켜도 정상으로 시작합니다.
- 치트 없는 자동 플레이로 전투와 패배, 멸망 뒤 새 게임까지 확인했습니다. 배포 롬 자체도 무작위 입력으로 오래 돌려 멈춤이 없었습니다.

정상 난이도로 영지를 하나씩 차지해 통일까지 플레이한 것은 아니며, **실기 동작은 확인하지 않았습니다.** 문제를 발견하면 Issues에 알려 주세요. 스크린샷을 함께 올려 주시면 빨리 고칠 수 있습니다.

## 스크린샷
| | |
| --- | --- |
| ![시나리오 선택](docs/images/02_scenario.png)<br>시나리오 선택 | ![다이묘 선택](docs/images/03_select.png)<br>다이묘 선택 |
| ![다이묘 능력치](docs/images/04_ability.png)<br>다이묘 능력치 | ![영지 정보와 명령 메뉴](docs/images/05_command.png)<br>영지 정보와 명령 메뉴 |
| ![무장 목록](docs/images/06_officers.png)<br>무장 목록 | ![풍작](docs/images/07_harvest.png)<br>풍작 |
| ![태풍](docs/images/08_typhoon.png)<br>태풍 | ![동맹 제의](docs/images/09_proposal.png)<br>동맹 제의 |
| ![전투](docs/images/10_battle.png)<br>전투 | ![포로 처우 결정](docs/images/11_captive.png)<br>포로 처우 결정 |
| ![보물고](docs/images/12_vault.png)<br>보물고 | ![통일 기록](docs/images/13_unify.png)<br>통일 기록 |
| ![통일 엔딩](docs/images/14_ending.png)<br>통일 엔딩 | ![엔딩 마지막 화면](docs/images/15_end.png)<br>엔딩 마지막 화면 |
| ![가보 교환](docs/images/16_trade.png)<br>가보 교환 (2인 통신) | ![대전 상대 난입](docs/images/17_join.png)<br>대전 상대 난입 (2인 통신) |

풍작·태풍·전투·포로 화면과 통일 엔딩은 확인용 치트로 진행한 것입니다.

## 문서
- [CHANGELOG.md](CHANGELOG.md) — 변경 기록
- [docs/TECHNICAL.md](docs/TECHNICAL.md) — ROM 구조와 한글화 방법
- [docs/BUILD.md](docs/BUILD.md) — 직접 빌드하는 방법
- [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md) — 글꼴
- [RIGHTS.md](RIGHTS.md) — 권리 및 외부 자료
