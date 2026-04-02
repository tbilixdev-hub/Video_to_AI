import json
import os
import sys
from pathlib import Path


def load_json(path: Path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def nearest_frame(ts, frames):
    best = None
    bestdt = 1e9
    for f in frames:
        dt = abs(f.get("timestamp", 0) - ts)
        if dt < bestdt:
            best = f
            bestdt = dt
        elif f.get("timestamp", 0) > ts and dt > bestdt:
            break
    return best, bestdt


def main():
    base = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("output")
    dataset_path = base / "dataset_with_embeddings.json"
    frames_path = base / "frames_metadata.json"
    out_path = base / "export_gpt_claude_context.jsonl"

    if not dataset_path.exists():
        raise SystemExit(f"Dataset not found: {dataset_path}")

    data = load_json(dataset_path)
    segments = data.get("segments", [])
    frames = load_json(frames_path) if frames_path.exists() else []
    frames_sorted = sorted(frames, key=lambda f: f.get("timestamp", 0))

    with open(out_path, "w", encoding="utf-8") as wf:
        for seg in segments:
            start = seg.get("start", seg.get("start_time", 0))
            end = seg.get("end", seg.get("end_time", start))
            txt = (seg.get("text") or "").strip()

            frame_caption = ""
            if frames_sorted:
                frame, dt = nearest_frame(start, frames_sorted)
                if frame:
                    objs = [
                        o.get("class", "")
                        for o in frame.get("detected_objects", [])
                        if isinstance(o, dict) and o.get("class")
                    ]
                    obj_txt = ", ".join(sorted(set(objs))) if objs else "(no objects detected)"
                    frame_caption = (
                        f"Nearest frame @ {frame.get('timestamp', 0):.2f}s (Δt={dt:.2f}s): "
                        f"objects: {obj_txt}"
                    )

            context = txt if not frame_caption else f"Transcript ({start:.2f}-{end:.2f}s): {txt}\n{frame_caption}"

            record = {
                "timestamp_start": start,
                "timestamp_end": end,
                "context": context,
            }
            wf.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
