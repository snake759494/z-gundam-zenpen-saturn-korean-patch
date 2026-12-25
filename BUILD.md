# 빌드 방법

정품 디스크 이미지, Python 3.11+ (Pillow, numpy, numba), 나눔스퀘어 네오(cBd) 글꼴이 필요합니다. 컴파일러는 필요 없습니다(자막 코드는 `sh2.py` 가 직접 어셈블합니다).

## 작업 폴더 구성

```
<루트>/
  rom/Kidou Senshi Z Gundam - Zenpen Zeta no Kodou (Japan) (Track 1).bin
  NanumSquareNeo-cBd.ttf
  work/         ← 이 저장소의 tools/ 안의 파일
    tr/         ← 이 저장소의 data/ 안의 파일
    font/       ← 이 저장소의 font/ 안의 파일
```

## 순서

1. `python work/un.py` — Track 1 의 파일을 풀어 `work/un.pkl` 을 만듭니다. 게임 데이터라 저장소에 넣지 않았습니다.
2. 스태프롤 원본 배치 자료(`work/staff.npy`, `work/staffln.json`)도 디스크에서 만드는 중간 자료이며 저장소에 없습니다. 원본 스태프롤 그림을 512픽셀 폭으로 편 배열과 각 줄의 위아래 좌표입니다.
3. `cat work/tr/mov.txt work/tr/voi.txt > work/tr/subs.txt` — 동영상 자막과 음성 자막을 합칩니다.
4. `PYTHONIOENCODING=utf-8 python work/build.py "rom/Kidou Senshi Z Gundam - Zenpen Zeta no Kodou (Korean) (Track 1).bin"` — 번역을 모두 넣은 이미지를 만듭니다.
