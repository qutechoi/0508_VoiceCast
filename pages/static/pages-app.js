const TONE_GUIDES = {
  friendly: '친근하고 다정하게',
  calm: '차분하고 명료하게',
  energetic: '활기차고 빠르게',
  news: '뉴스 브리핑처럼 정확하게',
  storytelling: '이야기를 들려주듯 몰입감 있게',
};

function splitTextIntoSegments(text, maxChars = 360) {
  const normalized = text.trim().replace(/\s+/g, ' ');
  if (!normalized) return [];

  const sentences = normalized
    .split(/(?<=[.!?。！？.])\s+|(?<=다\.)\s*/u)
    .map((piece) => piece.trim())
    .filter(Boolean);

  const source = sentences.length ? sentences : [normalized];
  const segments = [];
  let current = '';

  for (const sentence of source) {
    if (!current) {
      current = sentence;
    } else if (current.length + 1 + sentence.length <= maxChars) {
      current = `${current} ${sentence}`;
    } else {
      segments.push(current);
      current = sentence;
    }
  }
  if (current) segments.push(current);
  return segments;
}

function makePodcastScript({ title, text, tone, hosts }) {
  const [hostA, hostB] = hosts;
  const toneGuide = TONE_GUIDES[tone] || TONE_GUIDES.friendly;
  const segments = splitTextIntoSegments(text);
  const safeTitle = title.trim() || 'Untitled VoiceCast';

  const lines = [
    `${hostA}: 안녕하세요. 오늘의 VoiceCast는 '${safeTitle}'입니다.`,
    `${hostB}: 이번 에피소드는 ${toneGuide} 들려드릴게요.`,
  ];

  segments.forEach((segment, index) => {
    const speaker = index % 2 === 0 ? hostA : hostB;
    const listener = speaker === hostA ? hostB : hostA;
    lines.push(`${speaker}: ${segment}`);
    if (index < segments.length - 1) {
      lines.push(`${listener}: 좋아요. 이어서 핵심을 조금 더 들어볼게요.`);
    }
  });

  lines.push(
    `${hostB}: 오늘 이야기를 한 문장으로 정리하면, 직접 만들어보는 습관이 가장 빠른 학습법이라는 점입니다.`,
    `${hostA}: 지금까지 VoiceCast였습니다. 다음 글도 팟캐스트로 바꿔볼게요.`,
  );
  return lines.join('\n');
}

function writeString(view, offset, string) {
  for (let i = 0; i < string.length; i += 1) {
    view.setUint8(offset + i, string.charCodeAt(i));
  }
}

function createWavBlob(script) {
  const sampleRate = 22050;
  const durationSeconds = Math.min(12, Math.max(1.2, script.length / 95));
  const totalSamples = Math.floor(sampleRate * durationSeconds);
  const buffer = new ArrayBuffer(44 + totalSamples * 2);
  const view = new DataView(buffer);

  writeString(view, 0, 'RIFF');
  view.setUint32(4, 36 + totalSamples * 2, true);
  writeString(view, 8, 'WAVE');
  writeString(view, 12, 'fmt ');
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true);
  view.setUint16(22, 1, true);
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * 2, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);
  writeString(view, 36, 'data');
  view.setUint32(40, totalSamples * 2, true);

  for (let i = 0; i < totalSamples; i += 1) {
    const t = i / sampleRate;
    const frequency = Math.floor(t * 2) % 2 === 0 ? 440 : 554;
    const amplitude = Math.floor(9000 * Math.sin(2 * Math.PI * frequency * t));
    view.setInt16(44 + i * 2, amplitude, true);
  }

  return new Blob([buffer], { type: 'audio/wav' });
}

const button = document.querySelector('#generate');
const result = document.querySelector('#result');
const audio = document.querySelector('#audio');
const scriptEl = document.querySelector('#script');
const download = document.querySelector('#download');
let currentAudioUrl = null;

button.addEventListener('click', () => {
  const text = document.querySelector('#text').value.trim();
  if (text.length < 10) {
    alert('본문을 10자 이상 입력해주세요.');
    return;
  }

  const script = makePodcastScript({
    title: document.querySelector('#title').value,
    text,
    tone: document.querySelector('#tone').value,
    hosts: ['민준', '서연'],
  });

  if (currentAudioUrl) URL.revokeObjectURL(currentAudioUrl);
  currentAudioUrl = URL.createObjectURL(createWavBlob(script));

  audio.src = currentAudioUrl;
  download.href = currentAudioUrl;
  scriptEl.textContent = script;
  result.classList.remove('hidden');
});
