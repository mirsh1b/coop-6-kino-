"""Build only the four wardrobe-continuity cuts from the existing shot tracks."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2] / "assets/visual/clips"


def generate():
    for variant, first in (("r1", 1), ("r2", 3)):
        for side, tail in enumerate((7, 8)):
            prev = json.loads((ROOT / f"e08_threshold_p{first + side:02}.json").read_bytes())
            clip = json.loads((ROOT / f"e08_canopy_s06p{tail:02}.json").read_bytes())
            clip["props"]["thresh_wrap"] = {"worn": prev["props"]["thresh_wrap"]["worn"]}
            # This dressing includes the canopy's stationary frame as well. Keep
            # the settled fabric from the same take, rather than exposing bare rails.
            x = prev["props"]["thresh_fabric"]["transform"][-1][1:]
            clip["props"]["thresh_fabric"] = {"transform": [[0, *x], [clip["duration"], *x]]}
            # Preserve the entry and exit lens of the contiguous take. During the
            # settling beat move to an eye-level medium view; the original camera
            # cropped the forearm below the picture.
            if variant=='r1':
                from e08_r1_sleeve import frame_r1
                frame_r1(clip,side)
            if variant=="r2":
                vx, vy = [(-.67,1.99),(-2.15,1.97)][side]
                for key in clip["camera"][1:-1]:
                    t=key[0]/clip["duration"]
                    ax, ay = -1.22-.36*t, 3.41+.33*t
                    key[1:]=[round(vx+.055*t,4),round(vy+.07*t,4),1.48,
                             round(ax,4),round(ay,4),1.30,32+side*2]
            out = ROOT / f"e08_exit_wrap_{variant}p{tail:02}.json"
            out.write_text(json.dumps(clip,ensure_ascii=False,separators=(",",":"))+"\n", encoding="utf-8")


if __name__ == "__main__":
    generate()
