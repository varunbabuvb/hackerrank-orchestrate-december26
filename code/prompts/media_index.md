Inspect this marketing ad creative and return **ONLY** a compact JSON object describing what a viewer actually sees and hears. Do not speculate about performance or invent unseen details.

For an **image** (`.jpg`), return:
```json
{
  "media_type": "image",
  "summary": "1-2 concise sentences describing the visual scene and main message.",
  "subjects_and_objects": ["key people, products, logos, backgrounds, props"],
  "on_screen_text": ["exact visible headlines, labels, prices, badges, or disclaimers"],
  "cta_visible": "exact button/CTA text or null",
  "offer_or_hook": "key offer, benefit, or visual hook shown or null",
  "language": "detected language",
  "notable_details": ["layout/context/framing details that could affect conversion or eligibility"]
}
```

For a **video** (`.mp4`), return:
```json
{
  "media_type": "video",
  "duration_approx": "MM:SS",
  "summary": "1-2 concise sentences describing the video story and payoff.",
  "opening_hook": "what appears in the first 00:00–00:03",
  "product_demo_timestamp": "MM:SS–MM:SS or null",
  "segments": [
    {
      "timestamp": "MM:SS–MM:SS",
      "visual": "concise description of the scene",
      "on_screen_text": "exact text shown or null",
      "audio_or_voiceover": "spoken line/music/SFX summary or null"
    }
  ],
  "cta_visible": "exact end-card/CTA text or null",
  "offer_or_hook": "key offer or benefit or null",
  "language": "detected language",
  "notable_details": ["pacing, framing, late product demo, market/location cues, etc."]
}
```

Rules:
- Keep strings concise and factual.
- Quote on-screen text accurately when legible.
- For videos, list 3–8 chronological segments with accurate `MM:SS–MM:SS` timestamps measured from the start of the video.
- Output strictly valid JSON (no markdown fences, no commentary).
