"""Evidence-gated model of the four in-level shop power-ups.

This module models resource accounting and hypothetical effects only. It never
touches the game or assumes prices, charges, or Extra Tray slot increments.
"""
from dataclasses import dataclass, field
from typing import Optional


POWER_UPS = {
    "extra_tray": {
        "display_name": "Extra Tray",
        "button_index": 1,
        "effect": "increase_conveyor_capacity",
    },
    "magic_glove": {
        "display_name": "Magic Glove",
        "button_index": 2,
        "effect": "select_any_board_circle_to_conveyor",
    },
    "angel_slime": {
        "display_name": "Angel Slime",
        "button_index": 3,
        "effect": "clear_pixels_matching_selected_circle_colour",
    },
    "dragon_roar": {
        "display_name": "Dragon Roar",
        "button_index": 4,
        "effect": "clear_all_pixels_of_selected_colour",
    },
}


@dataclass
class PowerUpInventory:
    """Known gold and power-up stock; unknown values remain None."""
    gold: Optional[int] = None
    prices: dict = field(default_factory=dict)
    charges: dict = field(default_factory=dict)
    extra_tray_slots: Optional[int] = None

    def validate(self):
        errors = []
        if self.gold is not None and (type(self.gold) is not int or self.gold < 0):
            errors.append("Gold must be a known non-negative integer or None")
        for name, price in self.prices.items():
            if name not in POWER_UPS:
                errors.append(f"Unknown power-up price key: {name}")
            if type(price) is not int or price < 0:
                errors.append(f"Invalid price for {name}")
        for name, count in self.charges.items():
            if name not in POWER_UPS:
                errors.append(f"Unknown power-up inventory key: {name}")
            if type(count) is not int or count < 0:
                errors.append(f"Invalid charge count for {name}")
        if self.extra_tray_slots is not None and (
            type(self.extra_tray_slots) is not int or self.extra_tray_slots < 0
        ):
            errors.append("Extra Tray slot increment must be a non-negative integer or None")
        return errors

    def record_level_gold_reward(self, amount):
        """Record an observed level reward; reject guesses and malformed values."""
        if type(amount) is not int:
            raise TypeError("Level gold reward must be a non-negative integer")
        if amount < 0:
            raise ValueError("Level gold reward must be a non-negative integer")
        if self.gold is None:
            raise ValueError("Current gold balance must be observed before adding a reward")
        self.gold += amount
        return self.gold

    def can_afford(self, name):
        if not isinstance(name, str):
            raise TypeError("power-up name must be a string")
        if name not in POWER_UPS or self.gold is None or name not in self.prices:
            return None
        return self.gold >= self.prices[name]

    def purchase_plan(self, name):
        """Return a purchase recommendation, never debit gold or buy."""
        if not isinstance(name, str):
            raise TypeError("power-up name must be a string")
        if name not in POWER_UPS:
            return {
                "eligible": False,
                "reason": "UNKNOWN_POWER_UP",
                "purchase_performed": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
                "game_taps_enabled": False,
            }
        if self.validate():
            return {
                "eligible": False,
                "reason": "INVALID_RESOURCE_STATE",
                "purchase_performed": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
                "game_taps_enabled": False,
            }
        if self.gold is None or name not in self.prices:
            return {
                "eligible": None,
                "reason": "GOLD_OR_PRICE_UNOBSERVED",
                "purchase_performed": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
                "game_taps_enabled": False,
            }
        return {
            "eligible": self.gold >= self.prices[name],
            "reason": "AFFORDABLE" if self.gold >= self.prices[name] else "INSUFFICIENT_GOLD",
            "gold": self.gold,
            "price": self.prices[name],
            "purchase_performed": False,
            "live_execution_allowed": False,
            "gameplay_verified": False,
            "game_taps_enabled": False,
        }


def validate_report(inventory):
    """Non-breaking advisory report wrapper around PowerUpInventory.validate.

    Returns ok/result/error + explicit safety flags (all False).
    result is the list of validation error strings (empty list means valid).
    TypeError on non-inventory surfaces as ok=False. Does not mutate.
    Offline/advisory only.
    """
    try:
        if not isinstance(inventory, PowerUpInventory):
            raise TypeError(
                f"inventory must be PowerUpInventory, got {type(inventory).__name__}"
            )
        result = inventory.validate()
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


def can_afford_report(inventory, name):
    """Non-breaking advisory report wrapper around PowerUpInventory.can_afford.

    Returns ok/result/error + explicit safety flags (all False).
    result is True/False/None per the underlying contract.
    TypeError/ValueError surface as ok=False. Does not mutate.
    Offline/advisory only.
    """
    try:
        if not isinstance(inventory, PowerUpInventory):
            raise TypeError(
                f"inventory must be PowerUpInventory, got {type(inventory).__name__}"
            )
        result = inventory.can_afford(name)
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


def purchase_plan_report(inventory, name):
    """Non-breaking advisory report wrapper around PowerUpInventory.purchase_plan.

    Returns ok/result/error + explicit safety flags (all False).
    result is the purchase recommendation dict (never performs a purchase).
    TypeError/ValueError surface as ok=False. Does not mutate.
    Offline/advisory only.
    """
    try:
        if not isinstance(inventory, PowerUpInventory):
            raise TypeError(
                f"inventory must be PowerUpInventory, got {type(inventory).__name__}"
            )
        result = inventory.purchase_plan(name)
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


def record_level_gold_reward_report(inventory, amount):
    """Non-breaking advisory report wrapper around PowerUpInventory.record_level_gold_reward.

    Returns ok/result/error + explicit safety flags (all False).
    On success, result is the new gold balance and the inventory is mutated
    exactly as the underlying method would. On failure, inventory is unchanged
    and ok=False. Offline/advisory only; never enables purchases or taps.
    """
    try:
        if not isinstance(inventory, PowerUpInventory):
            raise TypeError(
                f"inventory must be PowerUpInventory, got {type(inventory).__name__}"
            )
        result = inventory.record_level_gold_reward(amount)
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


def describe_power_up_use(name, *, selected_colour=None, board_circle=None,
                          extra_slots=None):
    """Describe a candidate effect from observed inputs; do not apply it."""
    if not isinstance(name, str):
        raise TypeError("power-up name must be a string")
    flags = {
        "game_action_performed": False,
        "live_execution_allowed": False,
        "gameplay_verified": False,
        "game_taps_enabled": False,
    }
    if name not in POWER_UPS:
        return {"eligible": False, "reason": "UNKNOWN_POWER_UP", **flags}
    if name == "extra_tray":
        slots = extra_slots
        if type(slots) is not int or slots <= 0:
            return {"eligible": None, "reason": "SLOT_INCREMENT_UNOBSERVED", **flags}
        return {"eligible": True, "effect": "increase_conveyor_capacity",
                "slots_added": slots, **flags}
    if name == "magic_glove":
        if board_circle is None:
            return {"eligible": None, "reason": "BOARD_CIRCLE_NOT_SELECTED", **flags}
        return {"eligible": True, "effect": "select_any_board_circle_to_conveyor",
                "board_circle": board_circle, "visibility_bypass": True, **flags}
    if selected_colour is not None and not isinstance(selected_colour, str):
        raise TypeError("selected_colour must be a string or None")
    if selected_colour is not None and not selected_colour.strip():
        return {"eligible": None, "reason": "TARGET_COLOUR_UNOBSERVED", **flags}

    if selected_colour is None:
        return {"eligible": None, "reason": "TARGET_COLOUR_UNOBSERVED", **flags}
    effect = POWER_UPS[name]["effect"]
    return {"eligible": True, "effect": effect,
            "selected_colour": selected_colour, **flags}


def describe_power_up_use_report(name, *, selected_colour=None, board_circle=None,
                                 extra_slots=None):
    """Non-breaking advisory report wrapper around describe_power_up_use.

    Returns a dict with ok, result (or None), error (or None), and explicit
    safety flags. TypeError/ValueError from the underlying function surface
    as ok=False. No change to the existing return contract. Offline/advisory only.
    Does not mutate inputs.
    """
    try:
        result = describe_power_up_use(
            name,
            selected_colour=selected_colour,
            board_circle=board_circle,
            extra_slots=extra_slots,
        )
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
