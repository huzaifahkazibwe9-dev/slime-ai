import sqlite3
import time
from pathlib import Path

DB = Path(__file__).parent / "data" / "learning.db"
DB.parent.mkdir(exist_ok=True)


class Learner:
    def __init__(self):
        self.db = sqlite3.connect(DB)

        self.db.execute("""
            CREATE TABLE IF NOT EXISTS observations (
                id INTEGER PRIMARY KEY,
                board_hash TEXT,
                rule TEXT,
                predicted TEXT,
                actual TEXT,
                success INTEGER,
                created REAL
            )
        """)

        columns = {
            row[1]
            for row in self.db.execute(
                "PRAGMA table_info(observations)"
            )
        }

        if "source" not in columns:
            self.db.execute("""
                ALTER TABLE observations
                ADD COLUMN source TEXT NOT NULL DEFAULT 'legacy'
            """)

        # Identify the two known artificial test records.
        self.db.execute("""
            UPDATE observations
            SET source = 'test'
            WHERE board_hash = 'test-board'
              AND rule = 'shooting'
              AND predicted = 'red-pixel-1'
              AND actual = 'red-pixel-2'
              AND success = 0
        """)

        self.db.commit()

    def record(
        self,
        board_hash,
        rule,
        predicted,
        actual,
        source="gameplay"
    ):
        allowed_sources = {"gameplay", "test"}

        if not all(isinstance(value, str) for value in (board_hash, rule, predicted, actual, source)):
            raise TypeError("board_hash, rule, predicted, actual, and source must be strings")

        if source not in allowed_sources:
            raise ValueError("Invalid observation source")

        success = int(predicted == actual)

        self.db.execute("""
            INSERT INTO observations
            (board_hash, rule, predicted, actual,
             success, created, source)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            board_hash,
            rule,
            predicted,
            actual,
            success,
            time.time(),
            source
        ))

        self.db.commit()
        return success

    def record_report(
        self,
        board_hash,
        rule,
        predicted,
        actual,
        source="gameplay"
    ):
        """Non-breaking advisory report wrapper around record.

        Returns a dict with ok, result (or None), error (or None), and explicit
        safety flags. TypeError/ValueError from the underlying method surface
        as ok=False. No change to the existing record return contract on success.
        Offline/advisory only. Never enables gameplay taps.
        """
        try:
            result = self.record(board_hash, rule, predicted, actual, source)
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

    def confidence(self, rule):
        if not isinstance(rule, str):
            raise TypeError("rule must be a string")
        row = self.db.execute("""
            SELECT COUNT(*), COALESCE(SUM(success), 0)
            FROM observations
            WHERE rule = ?
              AND source = 'gameplay'
        """, (rule,)).fetchone()

        total, correct = row
        return correct / total if total else 0.0

    def confidence_report(self, rule):
        """Non-breaking advisory report wrapper around confidence.

        Returns a dict with ok, result (or None), error (or None), and explicit
        safety flags. TypeError from the underlying method surfaces as ok=False.
        No change to the existing float return contract on success.
        Offline/advisory only. Never enables gameplay taps.
        """
        try:
            result = self.confidence(rule)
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

    def history(self, limit=10):
        if limit is not None and (not isinstance(limit, int) or isinstance(limit, bool) or limit < 1):
            raise ValueError("limit must be a positive integer or None")
        if limit is None:
            limit = 10**9  # effectively unlimited for practical purposes
        return self.db.execute("""
            SELECT rule, predicted, actual, success
            FROM observations
            WHERE source = 'gameplay'
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

    def history_report(self, limit=10):
        """Non-breaking advisory report wrapper around history.

        Returns a dict with ok, result (or None), error (or None), and explicit
        safety flags. ValueError from the underlying method surfaces as ok=False.
        No change to the existing list-of-tuples return contract on success.
        Offline/advisory only. Never enables gameplay taps.
        """
        try:
            result = self.history(limit=limit)
            return {
                "ok": True,
                "result": result,
                "error": None,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }
        except ValueError as exc:
            return {
                "ok": False,
                "result": None,
                "error": str(exc),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }

    def source_counts(self):
        return self.db.execute("""
            SELECT source, COUNT(*)
            FROM observations
            GROUP BY source
            ORDER BY source
        """).fetchall()

    def source_counts_report(self):
        """Non-breaking advisory report wrapper around source_counts.

        Returns a dict with ok, result (or None), error (or None), and explicit
        safety flags. Currently does not raise; always ok=True with the list of
        (source, count) tuples. Offline/advisory only. Never enables gameplay taps.
        """
        try:
            result = self.source_counts()
            return {
                "ok": True,
                "result": result,
                "error": None,
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }
        except Exception as exc:  # defensive; method currently does not raise
            return {
                "ok": False,
                "result": None,
                "error": str(exc),
                "game_taps_enabled": False,
                "live_execution_allowed": False,
                "gameplay_verified": False,
            }

    def close(self):
        self.db.close()


if __name__ == "__main__":
    ai = Learner()

    print("LEARNING ENGINE — READ-ONLY DIAGNOSTIC")
    print("Source counts:", ai.source_counts())
    print("Gameplay shooting confidence:",
          ai.confidence("shooting"))
    print("Gameplay observations:", ai.history())

    ai.close()
