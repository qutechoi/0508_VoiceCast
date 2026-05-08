const button = document.querySelector('#generate');
const result = document.querySelector('#result');
const audio = document.querySelector('#audio');
const script = document.querySelector('#script');

button.addEventListener('click', async () => {
  button.disabled = true;
  button.textContent = '생성 중...';
  result.classList.add('hidden');

  try {
    const response = await fetch('/api/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        title: document.querySelector('#title').value,
        text: document.querySelector('#text').value,
        tone: document.querySelector('#tone').value,
        hosts: ['민준', '서연'],
      }),
    });

    if (!response.ok) {
      const error = await response.text();
      throw new Error(error);
    }

    const data = await response.json();
    audio.src = data.audio_url;
    script.textContent = data.script;
    result.classList.remove('hidden');
  } catch (error) {
    alert(`생성 실패: ${error.message}`);
  } finally {
    button.disabled = false;
    button.textContent = 'VoiceCast 만들기';
  }
});
