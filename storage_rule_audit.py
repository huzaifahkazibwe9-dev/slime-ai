import inspect
import json
from pathlib import Path

from conveyor_simulator import ConveyorSimulator
from execution_engine import run_multi_batch_schedule


def audit_storage_rules():
    tick_source = inspect.getsource(ConveyorSimulator.tick)
    reactivate_source = inspect.getsource(
        ConveyorSimulator.reactivate_group
    )
    signature = inspect.signature(run_multi_batch_schedule)

    zero_ammo_only = (
        "if shooter.ammo == 0" in tick_source
    )
    restores_ammo = (
        "ammo =" in reactivate_source
        or "ammo +=" in reactivate_source
    )
    default_disabled = (
        signature.parameters[
            "allow_storage_reactivation"
        ].default is False
    )

    report = {
        "audit": "Build11W_storage_rule_audit",
        "zero_ammo_only_return": zero_ammo_only,
        "reactivation_restores_ammo": restores_ammo,
        "reactivation_disabled_by_default": default_disabled,
        "live_execution_enabled": False,
        "live_execution_allowed": False,
        "gameplay_verified": False,
        "gameplay_rule_verified": False,
        "game_taps_enabled": False,
        "reactivation_policy": (
            "UNVERIFIED_KEEP_DISABLED"
            if zero_ammo_only and not restores_ammo
            else "REQUIRES_GAMEPLAY_CONFIRMATION"
        ),
        "limitations": [
            "This audits Python implementation, not actual game behaviour.",
            "Storage reactivation has not been verified through gameplay.",
            "Conveyor timing remains uncalibrated."
        ]
    }

    path = Path("data/storage_rule_audit_latest.json")
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        path.write_text(json.dumps(report, indent=2))
        report["report_written"] = True
    except OSError as exc:
        # Fail-closed for the audit logic itself; report writing is diagnostic only.
        # Do not let filesystem issues prevent the safety checks from completing.
        report["report_written"] = False
        report["report_write_error"] = str(exc)
        print(f"WARNING: could not write report file: {exc}")

    checks = [
        ("Return condition inspected", zero_ammo_only),
        ("No ammunition restoration detected", not restores_ammo),
        ("Reactivation disabled by default", default_disabled),
        ("Live execution disabled", not report["live_execution_enabled"]),
    ]

    print("\nBUILD11W STORAGE RULE AUDIT")
    print("=" * 48)

    for name, passed in checks:
        print(f"[{'PASS' if passed else 'FAIL'}] {name}")

    print("\nPolicy:", report["reactivation_policy"])
    print("Report:", path.resolve())

    if not all(passed for _, passed in checks):
        raise SystemExit("BUILD11W AUDIT FAILED")

    print("\nBUILD11W: ALL CHECKS PASSED")
    return report


if __name__ == "__main__":
    audit_storage_rules()


def audit_storage_rules_report():
    """Non-breaking advisory report wrapper around audit_storage_rules.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError/AttributeError/SystemExit from the
    underlying function surface as ok=False. No change to the existing
    return contract (dict on success). Offline/advisory only. Always includes
    game_taps_enabled=False, live_execution_allowed=False, and
    gameplay_verified=False. Never enables gameplay taps.
    """
    try:
        result = audit_storage_rules()
        return {
            "ok": True,
            "result": result,
            "error": None,
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }
    except (TypeError, ValueError, AttributeError, SystemExit) as exc:
        return {
            "ok": False,
            "result": None,
            "error": str(exc),
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }
