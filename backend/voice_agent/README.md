# LiveKit phone agent

## Run the worker locally

From the repository root, install backend dependencies and start the worker:

```bash
python -m pip install -r backend/requirements.txt
PYTHONPATH=backend python -m voice_agent.worker dev
```

The worker loads the root `.env`. It needs `LIVEKIT_URL`, `LIVEKIT_API_KEY`,
`LIVEKIT_API_SECRET`, `GEMINI_API_KEY`, and `SARVAM_API_KEY` in that file.

## Route inbound phone calls through Vobiz

The worker registers as `rag-voice-agent`. You said the LiveKit inbound SIP
trunk and individual dispatch rule already exist. Complete the Vobiz inbound
route in the Vobiz Console:

1. Under **SIP Trunk → Inbound Trunks → Origination URIs**, add the LiveKit SIP
   endpoint shown by your LiveKit project, with port `5060` and transport
   `UDP`. Enter the hostname and port only; omit `sip:`.
2. Set that URI as the primary URI on the Vobiz inbound trunk.
3. Link the active `+91` DID to that Vobiz inbound trunk.
4. In LiveKit Cloud, make sure the inbound trunk accepts this Vobiz route and
   the individual dispatch rule dispatches `rag-voice-agent`.
5. Enable LiveKit telephony region pinning for India so calls to/from Indian
   numbers stay in India.

Keep the worker running (or deploy it to LiveKit Cloud) so the dispatch rule
has an available worker to start. The outbound trunk is only needed if your
application will initiate phone calls or transfer callers to phone numbers; it
isn't needed to answer inbound calls. This repo currently has no outbound dial
or transfer feature.

If using secure trunking instead, Vobiz uses port `5061` with transport `TLS`,
and the LiveKit trunk must also require the matching media encryption settings.

On joining the room, the agent speaks the `agent.greeting` value from
`config/agent.yaml`, then listens and routes each transcript through the
existing Gemini/RAG conversation pipeline.
