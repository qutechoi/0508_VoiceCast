import re

from .models import VoiceCastRequest


TONE_GUIDES = {
    "friendly": "친근하고 다정하게",
    "calm": "차분하고 명료하게",
    "energetic": "활기차고 빠르게",
    "news": "뉴스 브리핑처럼 정확하게",
    "storytelling": "이야기를 들려주듯 몰입감 있게",
}


def split_text_into_segments(text: str, max_chars: int = 360) -> list[str]:
    """Split prose into readable podcast chunks without external LLM calls."""
    normalized = " ".join(text.strip().split())
    if not normalized:
        return []

    sentences = [piece.strip() for piece in re.split(r"(?<=[.!?。！？\.])\s+|(?<=다\.)\s*", normalized) if piece.strip()]
    if not sentences:
        sentences = [normalized]

    segments: list[str] = []
    current = ""
    for sentence in sentences:
        if not current:
            current = sentence
        elif len(current) + 1 + len(sentence) <= max_chars:
            current = f"{current} {sentence}"
        else:
            segments.append(current)
            current = sentence

    if current:
        segments.append(current)
    return segments


def make_podcast_script(request: VoiceCastRequest) -> str:
    host_a, host_b = request.hosts
    tone_guide = TONE_GUIDES.get(request.tone, TONE_GUIDES["friendly"])
    segments = split_text_into_segments(request.text)

    lines = [
        f"{host_a}: 안녕하세요. 오늘의 VoiceCast는 '{request.title}'입니다.",
        f"{host_b}: 이번 에피소드는 {tone_guide} 들려드릴게요.",
    ]

    for index, segment in enumerate(segments, start=1):
        speaker = host_a if index % 2 else host_b
        listener = host_b if speaker == host_a else host_a
        lines.append(f"{speaker}: {segment}")
        if index < len(segments):
            lines.append(f"{listener}: 좋아요. 이어서 핵심을 조금 더 들어볼게요.")

    lines.extend(
        [
            f"{host_b}: 오늘 이야기를 한 문장으로 정리하면, 직접 만들어보는 습관이 가장 빠른 학습법이라는 점입니다.",
            f"{host_a}: 지금까지 VoiceCast였습니다. 다음 글도 팟캐스트로 바꿔볼게요.",
        ]
    )
    return "\n".join(lines)
