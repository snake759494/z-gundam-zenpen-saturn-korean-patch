# 기동전사 Z건담 전편 제타의 고동 (세가새턴) 한글패치

세가새턴 게임 **기동전사 Z건담 전편 제타의 고동**(機動戦士Zガンダム 前編 ゼータの鼓動, T-13315G)의 비공식 한국어 번역 패치입니다.
번역 데이터와 빌드 도구를 담고 있습니다.

> **게임 데이터는 이 저장소에 없습니다.** 배포물은 원본 디스크에 적용하는 xdelta 바이너리 패치뿐입니다.
> 본인이 소유한 디스크에서 직접 추출한 이미지가 필요합니다.

현재 최신 릴리스는 **v1.0** 입니다. 자세한 내용은 [docs/RELEASE_NOTES_v1.0.md](docs/RELEASE_NOTES_v1.0.md)에 있습니다.

![타이틀](docs/images/01_title.png)

## 무엇이 한글화되었나

| 영역 | 상태 |
|---|---|
| 스테이지 대사 *(대화창)* | 283줄 |
| 동영상 대사·내레이션 | 한글 자막 141개 추가 |
| 막간·전투 컷·컨티뉴 음성 | 한글 자막 90개 추가 |
| 스테이지 제목 *(그림)* | 10개 전부 |
| 세이브(백업 RAM) 경고 화면 | 3종 전부 |
| 엔딩 스태프롤 *(그림)* | 185줄 전부 |
| 타이틀 | 원본 로고 유지, 아래에 작은 한글 제목 |

원본에는 동영상과 음성에 자막이 없습니다. 게임에 자막 출력 코드를 새로 넣어 화면 아래에 한글 자막을 띄웁니다.
대사와 자막은 [Galmuri](https://quiple.dev/font/galmuri)를 원래 크기 그대로, 제목과 스태프롤은 나눔스퀘어 네오로 그렸습니다.
외부 기계번역은 쓰지 않았습니다. 원래 영어인 메뉴(옵션, 컨티뉴, 계기판)와 주제가 가사는 원본 그대로입니다.

## 패치 적용 방법

### 준비물

- 정품 디스크(T-13315G)를 **2352바이트 raw(MODE1/2352)** 로 추출한 `.bin` 3개
- 세가새턴 에뮬레이터 (Ymir, Mednafen, SSF 등)와 새턴 BIOS

`.iso`(2048바이트)나 `.chd` 는 그대로 쓸 수 없습니다. `.chd` 는 `chdman extractcd` 로 `.bin`/`.cue` 를 먼저 만드세요.

### 방법 1 — 간편 적용 (Windows, 권장)

1. 릴리스에서 `z-gundam-zenpen-ss-korean-v1.0-easy-apply.zip` 을 받아 압축을 풉니다.
2. 원본 `.bin` 3개를 압축 푼 폴더에 복사합니다.
3. **`한글패치 적용하기.bat`** 을 더블클릭합니다. 원본 검증 → 패치 → 결과 검증이 자동으로 진행됩니다.
4. 같은 폴더에 생긴 **`.cue`** 파일을 에뮬레이터에서 엽니다.

### 방법 2 — xdelta 직접 실행

```bash
xdelta3 -d -s "Kidou Senshi Z Gundam - Zenpen Zeta no Kodou (Japan) (Track 1).bin" z-gundam-zenpen-ss-korean-v1.0.xdelta "Kidou Senshi Z Gundam - Zenpen Zeta no Kodou (Korean) (Track 1).bin"
```

그 다음 아래 내용으로 `.cue` 파일을 만듭니다. Track 2·3 은 원본을 그대로 씁니다.

```
FILE "Kidou Senshi Z Gundam - Zenpen Zeta no Kodou (Korean) (Track 1).bin" BINARY
  TRACK 01 MODE1/2352
    INDEX 01 00:00:00
FILE "Kidou Senshi Z Gundam - Zenpen Zeta no Kodou (Japan) (Track 2).bin" BINARY
  TRACK 02 AUDIO
    INDEX 00 00:00:00
    INDEX 01 00:02:00
FILE "Kidou Senshi Z Gundam - Zenpen Zeta no Kodou (Japan) (Track 3).bin" BINARY
  TRACK 03 AUDIO
    INDEX 00 00:00:00
    INDEX 01 00:01:74
```

### 원본 확인값

**Track 1 (데이터) — 334,303,872 바이트**

| 알고리즘 | 값 |
|---|---|
| MD5 | `87199e6748da40a50b34699d20071365` |
| SHA-1 | `8a519885387188e7e7939285744f2b4978239491` |
| SHA-256 | `b6aed7459dd0d131b9212559b6afac31da8fd517451e92d5c66ce822e7532ce1` |
| CRC32 | `09167B7E` |

**Track 2 (오디오) — 3,883,152 바이트** · 패치가 건드리지 않습니다

| 알고리즘 | 값 |
|---|---|
| MD5 | `b7c49297732ff5733094a65a3d2ddbbb` |
| SHA-1 | `4769b09f46dd46e154492fc698d62906a4356856` |
| SHA-256 | `788d504717af28feeffe45dd25f5d2277d7306a8cb422b0d1bb6b15062754435` |
| CRC32 | `3887EA8D` |

**Track 3 (오디오) — 11,094,384 바이트** · 패치가 건드리지 않습니다

| 알고리즘 | 값 |
|---|---|
| MD5 | `6fa68d3e51401f5ee5846f98a46da99e` |
| SHA-1 | `8f33aa4a9f812cc628e8dd9dfb422752145c53d1` |
| SHA-256 | `7c7cb8744ae8f425b741b055150f7527e6883dcf42c9bc6386e0b1d41e100372` |
| CRC32 | `A33A53D9` |

### 결과 확인값

**패치 결과 Track 1 — 334,303,872 바이트** (원본과 크기가 같습니다)

| 알고리즘 | 값 |
|---|---|
| MD5 | `f52df1bce674e581c264baa57de053e3` |
| SHA-1 | `8a62a42f7012a6db03f66d0d68fb47294764908c` |
| SHA-256 | `8874148810ebe1742f069c920d0d629888247b8f7af0c15ae2d8a522ebdb79db` |
| CRC32 | `E7186214` |

**패치 파일 `z-gundam-zenpen-ss-korean-v1.0.xdelta` — 711,882 바이트 (무압축)**

| 알고리즘 | 값 |
|---|---|
| SHA-256 | `19dc50fd0b97a9f4445c0abb75aefbedae0263e6d5f57a461591345bb63e060c` |

## 직접 빌드하기

[BUILD.md](BUILD.md) 를 보세요.

## 저장소 구성

```
tools/          빌드 도구 (LZ 재압축, 대사·그림 교체, 자막 엔진 SH-2 어셈블, 디스크 재구성)
data/           번역 데이터 (대사·동영상 자막·음성 자막·스태프롤)
font/           Galmuri (SIL OFL 1.1)
easy-apply/     릴리스 zip 에 들어가는 간편 적용 스크립트
docs/           릴리스 노트, 스크린샷
release/        SHA256SUMS
```

## 권리 관계

이 프로젝트는 **비공식 비상업 팬 번역**이며 반다이·세가 및 그 밖의 권리자와 관계가 없습니다.
디스크 이미지, BIOS, 에뮬레이터, `xdelta.exe` 는 이 저장소에 없습니다. 자세한 고지는 [NOTICE.md](NOTICE.md) 를 보세요.
