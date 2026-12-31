import subprocess
from datetime import datetime

ACTION = "com.slimeai.TEST"

ALLOWED_COMMANDS = {
    "PING",
    "STATUS",
    "PAUSE",
    "RESUME",
}

# Game interaction is deliberately disabled.
TAP_ENABLED = False


def send_command(command):
    # Fail closed on non-string or empty commands.
    if not isinstance(command, str):
        raise TypeError("Command must be a string")
    command = command.strip().upper()
    if not command:
        print("REJECTED: Empty command.")
        return False

    if command == "TAP" and not TAP_ENABLED:
        print("BLOCKED: Game tapping is not enabled.")
        return False

    if command not in ALLOWED_COMMANDS:
        print("REJECTED: Unknown command:", command)
        return False

    try:
        result = subprocess.run(
            [
                "am",
                "broadcast",
                "-a", ACTION,
                "--es", "command", command
            ],
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        # Fail closed: Android tools may be absent in offline environments.
        print("Communication error:", exc)
        return False

    if result.returncode != 0:
        print("Communication error:", result.stderr)
        return False

    print("Command sent:", command)
    return True


def system_status():
    """Print and return an advisory system status dict.

    Always includes explicit fail-closed safety flags.
    No behavioural change to command dispatch or TAP_ENABLED.
    """
    print("\nSLIME AI SYSTEM STATUS")
    print("======================")
    print("Time:", datetime.now().isoformat(timespec="seconds"))
    print("MacroDroid bridge: available for testing")
    print("Game tapping:", "ENABLED" if TAP_ENABLED else "DISABLED")
    print("Solver: under development")
    return {
        "game_taps_enabled": False,
        "live_execution_allowed": False,
        "gameplay_verified": False,
        "tap_enabled": TAP_ENABLED,
    }


if __name__ == "__main__":
    print("SLIME AI COMMAND DISPATCHER")
    print("===========================")

    system_status()

    send_command("PING")


def system_status_report():
    """Non-breaking advisory report wrapper around system_status.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. Exceptions from the underlying function surface as ok=False.
    No change to the existing dict contract of system_status.
    Offline/advisory only. Always includes game_taps_enabled=False,
    live_execution_allowed=False, and gameplay_verified=False.
    Never enables gameplay taps.
    """
    try:
        result = system_status()
        return {
            "ok": True,
            "result": result,
            "error": None,
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }
    except Exception as exc:
        return {
            "ok": False,
            "result": None,
            "error": str(exc),
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }


def send_command_report(command):
    """Non-breaking advisory report wrapper around send_command.

    Returns a dict with ok, result (bool or None), error (or None), and
    explicit safety flags. TypeError from the underlying function surfaces
    as ok=False. No change to the existing bool contract of send_command.
    Offline/advisory only. Always includes safety flags all False.
    Never enables gameplay taps.
    """
    try:
        result = send_command(command)
        return {
            "ok": True,
            "result": result,
            "error": None,
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }
    except TypeError as exc:
        return {
            "ok": False,
            "result": None,
            "error": str(exc),
            "game_taps_enabled": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
        }
