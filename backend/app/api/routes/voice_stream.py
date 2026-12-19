import asyncio

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sarvamai import RealtimeAudioInput, RealtimeEnd

from app.infrastructure.ai.sarvam_client import get_async_sarvam_client

router = APIRouter(prefix="/api/v1/voice", tags=["Voice"])


@router.websocket("/stream")
async def stream_voice(websocket: WebSocket):
    await websocket.accept()

    client = get_async_sarvam_client()

    try:
        async with client.speech_to_text_realtime_streaming.connect(
            language_code="auto",
            model="saaras:v4",
            stream_type="balanced",
            mode="transcribe",
            encoding="linear16",
            sample_rate="16000",
        ) as sarvam_socket:

            async def receive_transcripts():
                while True:
                    event = await sarvam_socket.recv()

                    if isinstance(event, bytes):
                        continue

                    event_type = getattr(event, "event", None)

                    if event_type in (
                        "transcript.partial",
                        "transcript.final",
                    ):
                        await websocket.send_json({
                            "event": event_type,
                            "text": event.text,
                            "language": event.language,
                        })

                    elif event_type == "error":
                        await websocket.send_json({
                            "event": "error",
                            "message": str(event),
                        })

                    elif event_type == "session.ended":
                        await websocket.send_json({"event": "session.ended"})
                        break

            transcript_task = asyncio.create_task(
                receive_transcripts()
            )

            try:
                while True:
                    message = await websocket.receive_json()

                    if message.get("event") == "audio":
                        await sarvam_socket.send_realtime_audio_input(
                            RealtimeAudioInput(
                                audio=message["audio"]
                            )
                        )

                    elif message.get("event") == "end":
                        await sarvam_socket.send_realtime_end(
                            RealtimeEnd()
                        )
                        break

                await transcript_task
                await websocket.close()

            finally:
                if not transcript_task.done():
                    transcript_task.cancel()
                    await asyncio.gather(
                        transcript_task,
                        return_exceptions=True
                    )

    except WebSocketDisconnect:
        pass
    except Exception as error:
        try:
            await websocket.send_json({
                "event": "error",
                "message": str(error),
            })
        except Exception:
            pass
