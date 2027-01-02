import json
from pathlib import Path

DATA = Path("data")

ORDER = ["bottom", "right", "top", "left"]

WHITE_POSITIONS = [
    "bottom_1", "right_2", "top_2", "left_1"
]

BLUE_POSITIONS = [
    "bottom_2", "right_1", "top_1", "left_2"
]


def build_timeline_report(observations):
    """Build a provisional conveyor timeline report from a dict of position observations.

    Fail-closed: raises TypeError on non-dict observations or non-dict items,
    ValueError on missing required positions or invalid ammo. Returns an advisory
    report with safety and verification flags false. No gameplay actions.
    """
    if not isinstance(observations, dict):
        raise TypeError("observations must be a dict mapping position_id to observation dicts")

    for pos_id, item in observations.items():
        if not isinstance(pos_id, str) or not pos_id.strip():
            raise TypeError("Every observation key must be a non-empty string position_id")
        if not isinstance(item, dict):
            raise TypeError(f"Observation for {pos_id!r} must be a dict")

    timeline = []
    for index, side in enumerate(ORDER):
        white_id = WHITE_POSITIONS[index]
        blue_id = BLUE_POSITIONS[index]

        if white_id not in observations or blue_id not in observations:
            raise ValueError(f"Missing observation at {side}")

        white_item = observations[white_id]
        blue_item = observations[blue_id]

        # Basic ammo sanity (advisory path still requires integer non-negative ammo)
        for label, item in (("white", white_item), ("blue_cyan", blue_item)):
            ammo = item.get("ammo")
            if type(ammo) is not int or ammo < 0:
                raise ValueError(f"Invalid ammunition for {label} candidate at {side}")

        timeline.append({
            "sequence": index + 1,
            "side": side,
            "white_candidate": white_item,
            "blue_cyan_candidate": blue_item,
        })

    white_ammo = [step["white_candidate"]["ammo"] for step in timeline]
    blue_ammo = [step["blue_cyan_candidate"]["ammo"] for step in timeline]

    return {
        "sequence": ORDER,
        "sequence_confirmed_by_user": True,
        "timestamps_known": False,
        "identity_verified": False,
        "gameplay_taps_enabled": False,
        "game_taps_enabled": False,
        "gameplay_verified": False,
        "live_execution_allowed": False,
        "candidate_tracks": {
            "white": {
                "candidate_shooter": "top_1",
                "ammo": white_ammo,
                "non_increasing": all(b <= a for a, b in zip(white_ammo, white_ammo[1:])),
            },
            "blue_cyan": {
                "candidate_shooter": "top_2",
                "ammo": blue_ammo,
                "non_increasing": all(b <= a for a, b in zip(blue_ammo, blue_ammo[1:])),
            },
        },
        "snapshots": timeline,
    }


def main():
    visual = json.loads(
        (DATA / "conveyor_visual_observations.json").read_text()
    )

    observations = {
        item["position_id"]: item
        for item in visual["observations"]
    }

    report = build_timeline_report(observations)

    output = DATA / "conveyor_timeline.json"
    output.write_text(json.dumps(report, indent=2))

    print("SLIME AI — CONVEYOR TIMELINE")
    print("=" * 42)

    for step in report["snapshots"]:
        print(
            f'{step["sequence"]}. {step["side"].upper():6} '
            f'white={step["white_candidate"]["ammo"]:2} '
            f'blue/cyan={step["blue_cyan_candidate"]["ammo"]:2}'
        )

    white_ammo = report["candidate_tracks"]["white"]["ammo"]
    blue_ammo = report["candidate_tracks"]["blue_cyan"]["ammo"]
    print("\nWhite ammunition:", white_ammo)
    print("Blue/cyan ammunition:", blue_ammo)
    print("Sequence confirmed by user: True")
    print("Timestamps known: False")
    print("Identity verified: False")
    print("Gameplay taps enabled: False")
    print("Report:", output)


if __name__ == "__main__":
    main()


def build_timeline_report_report(observations):
    """Non-breaking advisory report wrapper around build_timeline_report.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing return contract (dict report).
    Offline/advisory only. The wrapper itself does not mutate inputs.
    """
    try:
        result = build_timeline_report(observations)
        return {
            "ok": True,
            "result": result,
            "error": None,
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }
    except (TypeError, ValueError) as exc:
        return {
            "ok": False,
            "result": None,
            "error": str(exc),
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }
