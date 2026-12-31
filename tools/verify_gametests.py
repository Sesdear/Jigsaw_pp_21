#!/usr/bin/env python3
"""Fail closed unless the current GameTest server completed the entire suite."""
import argparse
import re
from pathlib import Path

# Minecraft's GameTestServer emits these two separate lines when it finishes.
# Restrict to the GameTestServer logger, rather than Gradle's exit message.
LOGGER = r"\bGameTestServer(?:/[^\]]*)?\]:\s*"
COMPLETE = re.compile(LOGGER + r"=+\s*(\d+) GAME TESTS COMPLETE IN \d+(?:\.\d+)? s\s*=+\s*$")
PASSED = re.compile(LOGGER + r"All (\d+) required tests passed :\)\s*$")
ANNOTATION = re.compile(r"^\s*@GameTest(?:\s*\(|\s*$)", re.MULTILINE)


def expected_tests(source: Path) -> int:
    count = sum(len(ANNOTATION.findall(p.read_text(encoding="utf-8")))
                for p in source.rglob("*.java"))
    if not count:
        raise ValueError("No declared GameTests found")
    return count


def verify(log: str, expected: int) -> None:
    if expected <= 0:
        raise ValueError("Expected GameTest count must be positive")
    complete = []
    passed = []
    for index, line in enumerate(log.splitlines()):
        line = re.sub(r"\x1b\[[0-9;]*m", "", line)
        if match := COMPLETE.search(line):
            complete.append((index, int(match[1])))
        if match := PASSED.search(line):
            passed.append((index, int(match[1])))
    if len(complete) != 1 or len(passed) != 1:
        raise ValueError("Missing or ambiguous GameTestServer completion/pass summary")
    if complete[0][1] != expected or passed[0][1] != expected or passed[0][0] <= complete[0][0]:
        raise ValueError(f"Expected {expected} completed and passed required tests; "
                         f"found completed={complete[0][1]}, passed={passed[0][1]}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    try:
        count = expected_tests(Path("src/gametest/java"))
        verify(args.log.read_text(encoding="utf-8", errors="replace"), count)
    except (OSError, ValueError) as error:
        parser.exit(1, f"GameTest verification failed: {error}\n")
    print(f"Verified successful completion of all {count} declared GameTests")


if __name__ == "__main__":
    main()
