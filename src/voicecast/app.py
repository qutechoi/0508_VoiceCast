from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from .models import VoiceCastRequest, VoiceCastResponse
from .script import make_podcast_script
from .tts import synthesize_demo_audio


DEFAULT_OUTPUT_DIR = Path("generated")


def create_app(output_dir: Path | str = DEFAULT_OUTPUT_DIR) -> FastAPI:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    app = FastAPI(
        title="0508 VoiceCast",
        description="Turn your writing into a podcast-style audio episode.",
        version="0.1.0",
    )

    static_dir = Path(__file__).resolve().parent / "static"
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

    @app.get("/", response_class=HTMLResponse)
    def index() -> str:
        return (static_dir / "index.html").read_text(encoding="utf-8")

    @app.post("/api/generate", response_model=VoiceCastResponse)
    def generate(request: VoiceCastRequest) -> VoiceCastResponse:
        voicecast_id = uuid4().hex
        script = make_podcast_script(request)
        audio_path = synthesize_demo_audio(script, output_dir / f"{voicecast_id}.wav")
        return VoiceCastResponse(
            id=voicecast_id,
            title=request.title,
            script=script,
            audio_url=f"/audio/{audio_path.name}",
            audio_path=audio_path,
        )

    @app.get("/audio/{filename}")
    def audio(filename: str) -> FileResponse:
        if "/" in filename or ".." in filename:
            raise HTTPException(status_code=400, detail="Invalid filename")
        path = output_dir / filename
        if not path.exists():
            raise HTTPException(status_code=404, detail="Audio file not found")
        return FileResponse(path, media_type="audio/wav", filename=filename)

    return app


app = create_app()
