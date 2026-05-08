# 0508 VoiceCast

내 글을 팟캐스트처럼 읽어주는 작은 웹 앱입니다. 글을 붙여넣으면 2인 진행자 대본으로 바꾸고, 브라우저에서 바로 재생할 수 있는 오디오 파일을 생성합니다.

## 주요 기능

- 긴 글을 읽기 좋은 팟캐스트 세그먼트로 분리
- 2인 진행자 대화체 대본 생성
- 분위기 선택: 친근하게, 차분하게, 활기차게, 뉴스처럼, 스토리텔링
- FastAPI 기반 API 제공
- 간단한 웹 UI 제공
- 테스트 환경에서도 동작하는 dependency-free WAV 오디오 생성기 포함

> 현재 MVP는 외부 TTS API 없이 동작하도록 데모 WAV를 생성합니다. 이후 `voicecast/tts.py`의 `synthesize_demo_audio()`를 VibeVoice, edge-tts, ElevenLabs, OpenAI TTS 등으로 교체하면 실제 음성 합성 앱으로 확장할 수 있습니다.

## 빠른 시작: FastAPI 로컬 버전

```bash
git clone https://github.com/qutechoi/0508_VoiceCast.git
cd 0508_VoiceCast
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e '.[test]'
python -m voicecast
```

브라우저에서 접속:

```text
http://127.0.0.1:8000
```

## Cloudflare Pages 배포

Cloudflare Pages는 Python FastAPI 서버를 직접 실행하지 않으므로, 이 레포에는 서버 없이 브라우저에서 동작하는 Pages 전용 정적 버전도 포함되어 있습니다.

로컬에서 정적 번들 생성:

```bash
python scripts/export_pages.py
```

생성 결과:

```text
dist/
├── index.html
└── static/
```

Cloudflare Dashboard에서 배포할 때:

- Framework preset: `None`
- Build command: `python scripts/export_pages.py`
- Build output directory: `dist`

Wrangler로 배포할 때:

```bash
npx wrangler login
python scripts/export_pages.py
npx wrangler pages deploy dist --project-name 0508-voicecast
```

## API 사용 예시

```bash
curl -X POST http://127.0.0.1:8000/api/generate \
  -H 'Content-Type: application/json' \
  -d '{
    "title": "오늘의 글",
    "text": "AI 도구를 이용해 매일 작은 앱을 만들어 보는 습관은 코딩 실력을 빠르게 끌어올립니다.",
    "tone": "friendly",
    "hosts": ["민준", "서연"]
  }'
```

응답 예시:

```json
{
  "id": "...",
  "title": "오늘의 글",
  "script": "민준: 안녕하세요...",
  "audio_url": "/audio/....wav",
  "audio_path": "generated/....wav"
}
```

## 프로젝트 구조

```text
0508_VoiceCast/
├── src/voicecast/
│   ├── app.py              # FastAPI 앱과 라우트
│   ├── models.py           # 요청/응답 모델
│   ├── script.py           # 글 → 팟캐스트 대본 변환
│   ├── tts.py              # 데모 WAV 생성기 / TTS 교체 지점
│   └── static/             # 웹 UI
├── tests/test_voicecast.py # 핵심 동작 테스트
├── pyproject.toml
├── requirements.txt
└── README.md
```

## 테스트

```bash
pytest -q
```

현재 테스트 항목:

- 긴 글을 적절한 세그먼트로 나누는지
- 2인 진행자 대본이 생성되는지
- 오디오 파일이 생성되는지
- `/api/generate` 엔드포인트가 대본과 오디오 URL을 반환하는지

## VibeVoice 등 실제 TTS로 확장하기

`src/voicecast/tts.py`의 함수를 같은 시그니처로 교체하면 됩니다.

```python
def synthesize_demo_audio(script: str, output_path: Path) -> Path:
    # 1. script를 VibeVoice 입력 형식으로 변환
    # 2. VibeVoice inference 실행
    # 3. 결과 wav/mp3를 output_path에 저장
    return output_path
```

추천 확장 방향:

- 진행자별 다른 목소리 지정
- 긴 글을 챕터별 오디오로 분리
- RSS/블로그 URL 입력 지원
- 생성된 오디오 다운로드/공유 링크 제공
- Telegram bot과 연결해 글 입력 → 음성 반환

## 개발 메모

이 프로젝트는 “좋은 오픈소스 레포를 관찰한 뒤, 내 문제에 맞게 작은 앱으로 변형해보기”라는 목표로 만든 MVP입니다. 처음부터 무거운 모델 의존성을 넣지 않고, API/UI/테스트 구조를 먼저 잡아 실제 TTS 엔진을 쉽게 갈아끼울 수 있게 구성했습니다.
