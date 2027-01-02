"""Evidence-aware, plan-only controller for Slime AI.

The controller never performs Android touch injection. It delegates planning
to the evidence-gated orchestration pipeline and reports whether a candidate
exists without treating a dry-run result as gameplay authorization.
"""
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
REPORT = DATA_DIR / "orchestration_latest.json"


class SlimeController:
    def __init__(self, data_dir=None):
        if data_dir is not None and not isinstance(data_dir, (str, Path)):
            raise TypeError("data_dir must be a string or Path or None")
        self.data_dir = Path(data_dir) if data_dir else DATA_DIR
        self.report_path = self.data_dir / "orchestration_latest.json"
        self.paused = False
        self.tap_enabled = False
        self.last_plan = None

    def readiness(self):
        try:
            value = json.loads(self.report_path.read_text(encoding="utf-8"))
            return value if isinstance(value, dict) else {}
        except (OSError, json.JSONDecodeError):
            return {}

    def status(self):
        report = self.readiness()
        evidence = report.get("evidence", {})
        planner = report.get("planner", {})
        evidence_gate_passed = (
            isinstance(evidence, dict)
            and evidence.get("evidence_gate_passed") is True
        )
        verified_plan = (
            evidence_gate_passed
            and report.get("decision")
            == "VERIFIED_PLAN_AVAILABLE_BUT_LIVE_ACTIONS_DISABLED"
            and isinstance(planner, dict)
            and bool(planner.get("recommended_group"))
        )
        return {
            "paused": self.paused,
            "mode": "PAUSED" if self.paused else "PLAN_ONLY",
            "tap_enabled": False,
            "gameplay_ready": False,
            "plan_available": verified_plan,
            "decision": report.get("decision", "NO_REPORT"),
            "evidence_gate_passed": evidence_gate_passed,
            "touch_injection": False,
            "gameplay_actions_performed": False,
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }

    def plan(self):
        if self.paused:
            return {
                "accepted": False,
                "reason": "Controller is paused.",
                "touch_events_sent": False,
                "live_execution_allowed": False,
            }

        try:
            from orchestration import run_orchestration

            observation = self.data_dir / "board_observation_latest.json"
            shooters = self.data_dir / "shooter_detection.json"
            report = run_orchestration(
                data_dir=str(self.data_dir),
                observation_path=str(observation) if observation.is_file() else None,
                shooter_path=str(shooters) if shooters.is_file() else None,
            )
            planner = report.get("planner", {})
            evidence = report.get("evidence", {})
            evidence_gate_passed = (
                isinstance(evidence, dict)
                and evidence.get("evidence_gate_passed") is True
            )
            group = planner.get("recommended_group")
            verified_plan = (
                evidence_gate_passed
                and report.get("decision")
                == "VERIFIED_PLAN_AVAILABLE_BUT_LIVE_ACTIONS_DISABLED"
                and bool(group)
            )
            self.last_plan = report

            return {
                "accepted": True,
                "mode": "PLAN_ONLY",
                "plan_available": verified_plan,
                "recommended_group": group if verified_plan else None,
                "decision": report.get("decision"),
                "evidence_gate_passed": evidence_gate_passed,
                "touch_events_sent": False,
                "live_execution_allowed": False,
                "gameplay_actions_performed": False,
            }
        except Exception as exc:
            return {
                "accepted": False,
                "mode": "PLAN_ONLY",
                "error": f"{type(exc).__name__}: {exc}",
                "touch_events_sent": False,
                "live_execution_allowed": False,
                "gameplay_actions_performed": False,
            }

    def execute(self, command):
        # Fail closed on non-string or empty commands (consistent with command_dispatcher).
        if not isinstance(command, str):
            return {
                "accepted": False,
                "reason": "Command must be a string.",
                "touch_events_sent": False,
                "live_execution_allowed": False,
            }
        command = command.strip().upper()
        if not command:
            return {
                "accepted": False,
                "reason": "Empty command.",
                "touch_events_sent": False,
                "live_execution_allowed": False,
            }

        if command == "STATUS":
            return self.status()

        if command == "PAUSE":
            self.paused = True
            return {"accepted": True, "paused": True}

        if command == "RESUME":
            self.paused = False
            return {"accepted": True, "paused": False}

        if command == "PLAN":
            return self.plan()

        if command == "TAP":
            return {
                "accepted": False,
                "reason": "Live touch execution is disabled.",
                "touch_events_sent": False,
                "live_execution_allowed": False,
            }

        return {
            "accepted": False,
            "reason": "Unknown command.",
            "touch_events_sent": False,
            "live_execution_allowed": False,
        }


def controller_status_report(controller):
    """Non-breaking advisory report wrapper around SlimeController.status.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying method surface
    as ok=False. No change to the existing return contract. Offline/advisory
    only. Always includes game_taps_enabled=False, live_execution_allowed=False,
    and gameplay_verified=False. Never enables gameplay taps.
    """
    try:
        if not isinstance(controller, SlimeController):
            raise TypeError("controller must be a SlimeController instance")
        result = controller.status()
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
