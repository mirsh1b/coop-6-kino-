"""One reversible room-radio edit. Input contains ONLY cues already granted to this seat.

The early film and physical projector are not recut. An unrelated present-day
dispatch straddles the authentic freeze; the listener reacts after recognition.
Each bit of the original radio file plays once, at 1x, on its own bus.
"""

def edit_training(cues, edit):
    split = edit["splitMs"]
    result = []
    for cue in cues:
        line = cue.get("lineId")
        if line == "E07.L001":
            result.append({**cue, "atMs": edit["responseAtMs"]})
            continue
        if line != "E07.L002" or not cue.get("url"):
            result.append(cue)
            continue
        segments = cue.get("segments", ())
        if (len(segments) != 3 or cue.get("bus") != "radio"
                or cue.get("durationMs") != 10699 or cue.get("envelopeHz") != 25
                or split % 40 or not segments[1]["endMs"] <= split <= segments[2]["atMs"]):
            raise ValueError("training-room radio must be conformed to its original speech master")
        for i, (start, end, at, lines) in enumerate((
            (0, split, edit["dispatchAtMs"], segments[:2]),
            (split, cue["durationMs"], edit["returnAtMs"], segments[2:]),
        )):
            updated = {**cue, "id": cue["id"] + (".return" if i else ""), "atMs": at,
                       "durationMs": end - start, "text": " ".join(s["text"] for s in lines),
                       "segments": [{**s, "atMs": s["atMs"]-start, "endMs": s["endMs"]-start} for s in lines],
                       "envelope": cue["envelope"][start//40:(end+39)//40],
                       "speakerLabel": "Рация · " + cue["speakerLabel"] if cue.get("speakerLabel") else "Рация"}
            if start:
                updated["sampleOffsetMs"] = start
            for key in ("speechStartMs", "speechEndMs"):
                if key in cue:
                    updated[key] = max(0, min(end-start, cue[key]-start))
            result.append(updated)
    return sorted(result, key=lambda x: x["atMs"])
