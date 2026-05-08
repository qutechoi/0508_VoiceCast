from pathlib import Path

from fastapi.testclient import TestClient

from voicecast.app import create_app
from voicecast.models import VoiceCastRequest
from voicecast.script import make_podcast_script, split_text_into_segments
from voicecast.tts import synthesize_demo_audio


def test_split_text_into_segments_balances_long_text():
    text = "첫 문장입니다. 둘째 문장은 조금 더 깁니다. 셋째 문장입니다. 넷째 문장입니다."

    segments = split_text_into_segments(text, max_chars=25)

    assert len(segments) >= 2
    assert all(len(segment) <= 35 for segment in segments)
    assert "첫 문장" in segments[0]


def test_make_podcast_script_creates_two_host_dialogue():
    request = VoiceCastRequest(
        title="나의 글",
        text="AI 도구를 이용해 매일 작은 앱을 만들어 보는 습관에 대한 글입니다.",
        tone="friendly",
        hosts=("민준", "서연"),
    )

    script = make_podcast_script(request)

    assert "민준" in script
    assert "서연" in script
    assert "나의 글" in script
    assert "AI 도구" in script
    assert script.count("민준:") >= 1
    assert script.count("서연:") >= 1


def test_synthesize_demo_audio_writes_file(tmp_path):
    output = synthesize_demo_audio("민준: 안녕하세요\n서연: 반갑습니다", tmp_path / "voicecast.wav")

    assert output.exists()
    assert output.suffix == ".wav"
    assert output.stat().st_size > 44


def test_generate_endpoint_returns_script_and_audio_url(tmp_path):
    app = create_app(output_dir=tmp_path)
    client = TestClient(app)

    response = client.post(
        "/api/generate",
        json={
            "title": "테스트 방송",
            "text": "오늘은 깃허브 레포를 이용해 빠르게 앱을 만드는 이야기를 해봅니다.",
            "tone": "energetic",
            "hosts": ["민준", "서연"],
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "테스트 방송"
    assert "민준" in data["script"]
    assert data["audio_url"].startswith("/audio/")
    assert Path(tmp_path, data["audio_url"].split("/audio/", 1)[1]).exists()
