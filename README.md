# 윤초 · Leap Second

사진도, 촬영도, 영상 생성 AI도 쓰지 않고 **코드로만 그린 4분 22초 단편영화**의 제작 자료입니다.

[![단편영화 윤초](images/thumbnail.jpg)](https://youtu.be/fkC8RO_m2oo)

**▶ 본편 보기: https://youtu.be/fkC8RO_m2oo**

**▶ 만드는 과정 보기(1분 44초): https://youtu.be/qjhjxnfdkyE**

40년 전 섣달그믐 밤, 젊은 역장은 1초도 어기지 않으려고 달려오던 어머니를 두고 막차를 보냈습니다. 그리고 오늘 밤 자정, 1초가 덤으로 더해집니다. 온 세상이 멈춘 그 1초 동안 늙은 역장만 움직일 수 있습니다.

> **In English.** *Leap Second* is a 4 min 22 sec short film drawn entirely with code: puppets, sets, snow, sound effects and music. No footage, no photos, no AI video generator. The Python code was written by Claude (Anthropic) and rendered with Blender. [Watch it on YouTube](https://youtu.be/fkC8RO_m2oo) (English, Japanese and Chinese subtitles).

## 숫자로 보기

| 항목 | 값 |
| --- | --- |
| 길이 | 4분 22초 |
| 그린 그림 | 2,954장 |
| 움직임 | 1초에 12장, 인형 스톱모션 방식 |
| 장면을 그리고 소리를 만든 코드 | 파이썬 9개 파일, 약 1,580줄 |
| 멈춘 눈송이 | 11,000개 |
| 화면 | 1920 × 816, 24fps |
| 쓴 도구 | Blender(bpy), Python, FFmpeg |
| 사진, 촬영 영상, 녹음한 소리, 영상 생성 AI | 쓰지 않음 |

## 만든 순서

### 1. 회색 공에서 시작

처음 나온 그림은 회색 공 여섯 개였습니다. 그다음 눈 내리는 산골 역을 짓고, 인형을 하나씩 세웠습니다.

![처음 그린 그림들](images/first-pictures.jpg)

### 2. 뼈대 → 모양 → 재질 → 빛 → 눈

같은 장면을 단계별로 다시 그린 그림입니다.

| 뼈대 | 모양 |
| --- | --- |
| ![뼈대](images/step1-wire.jpg) | ![모양](images/step2-clay.jpg) |

| 재질 | 빛 |
| --- | --- |
| ![재질](images/step3-color.jpg) | ![빛](images/step4-lit.jpg) |

![멈춘 눈](images/step5-snow.jpg)

### 3. 인형은 1초에 12장씩

손으로 조금씩 옮겨 찍은 인형극처럼 보이도록, 일부러 움직임을 뚝뚝 끊었습니다. 자세는 `film/puppets.py`가, 연기와 카메라는 `film/shots.py`가 맡습니다.

![인형](images/puppet.jpg)

### 4. 멈춘 눈 속에 남는 길

멈춘 1초 동안 역장이 걸으면 공중에 멈춰 있던 눈송이가 몸에 밀려나 지나온 길이 남습니다. `shots.py`의 `carver()`가 하는 일입니다.

![멈춘 눈 속의 역장](images/frozen-snow.jpg)

### 5. 색과 필름 입자

왼쪽이 색을 입힌 화면, 오른쪽이 처음 그린 그대로입니다. 40년 전 장면은 화면 폭을 좁히고 색을 빼서 구분했습니다.

![색 보정 전후](images/grade.jpg)

### 6. 소리도 계산으로

시곗바늘, 눈 밟는 소리, 호루라기, 기차 경적, 오르골과 현악기까지 `film/audio.py`가 파형을 계산해서 만듭니다. 녹음하거나 내려받은 소리는 없습니다.

### 7. 2,954장을 이어 붙이기

![그린 그림 전부](images/all-frames.jpg)

## 저장소 구성

| 위치 | 내용 |
| --- | --- |
| `film/kit.py`, `world.py`, `puppets.py` | 재질과 기본 모양, 역과 기차와 눈, 인형 |
| `film/shots.py`, `edl.py` | 장면마다의 연기, 카메라, 빛 / 장면 순서와 길이 |
| `film/render.py`, `post.py` | 그림 그리기 / 색, 자막, 크레딧, 영상으로 묶기 |
| `film/audio.py` | 효과음과 음악 |
| `film/subs.py`, `subtitles/` | 영어, 일본어, 중국어 간체와 번체 자막 |
| `film/qa.py`, `sheet.py` | 빠진 그림과 튀는 장면 찾기 / 한눈에 보는 그림판 |
| `promo/` | 메이킹 영상, 세로 홍보 영상, 예고편을 만든 코드 |
| `images/` | 이 문서에 쓴 그림 |

## 직접 그려 보기

파이썬 3.13, FFmpeg, 나눔 글꼴(`fonts-nanum`)이 필요합니다. 리눅스에서만 실행해 봤습니다.

```bash
pip install -r requirements.txt

# 한 장면만 작게 그려 보기 (L1: 공중에 멈춘 아이)
python film/render.py build/frames 240 8 4 L1

# 전체를 만들 때
python film/render.py build/frames 476 5 0 all
python film/audio.py
python film/post.py build/frames build/leap-second.mp4 build/audio.wav
```

`render.py` 뒤의 값은 차례로 저장 위치, 세로 크기, 빛 계산 횟수, 몇 장마다 그릴지(0이면 전체를 듬성듬성 먼저 그린 뒤 채웁니다), 장면 이름입니다. 전체를 그리는 데는 4코어 CPU에서 네 시간 안팎이 걸립니다.

## 알아 두실 점

- 이야기, 장면 구성, 코드, 음악은 모두 AI인 Claude(Anthropic)가 만들었고, 제작은 Red piggy(붉은도야지)가 맡았습니다.
- 달재역은 실제로 없는 역입니다. 한국의 실제 윤초는 오전 9시에 들어가며, 자정은 이야기를 위해 바꾼 설정입니다.
- 작은 크기(1120 × 476)로 그린 뒤 키운 영상이라 큰 화면에서는 조금 부드럽게 보입니다.
- 코드가 촘촘하게 줄여 쓰여 있어서 읽기 편한 교재용은 아닙니다.

## 만든 곳

- 유튜브: [Red piggy](https://www.youtube.com/@Redpiggy)
- 본편: https://youtu.be/fkC8RO_m2oo
- 메이킹: https://youtu.be/qjhjxnfdkyE

## 라이선스

코드는 [MIT 라이선스](LICENSE)입니다. 영화 본편과 이 저장소의 그림, 자막은 MIT에 포함되지 않습니다. 소개나 수업에서 쓰실 때는 「윤초」와 유튜브 Red piggy를 함께 적어 주세요.
