import dataclasses
import json
import sys
from enum import Enum
from pathlib import Path
from typing import List

class TestStatus(Enum):
    """The test status enum."""
    PASSED = 1
    FAILED = 2
    SKIPPED = 3
    ERROR = 4

@dataclasses.dataclass
class TestResult:
    """The test result dataclass."""
    name: str
    status: TestStatus

### DO NOT MODIFY THE CODE ABOVE ###
### Implement the parsing logic below ###

def parse_test_output(stdout_content: str, stderr_content: str) -> List[TestResult]:
    """
    Parse the test output content and extract test results.
    Parses vitest verbose reporter output.
    Format:  × tests/file.ts > suite > test name   (FAILED)
             ✓ tests/file.ts > suite > test name   (PASSED)
    """
    import re

    combined = stdout_content + '\n' + stderr_content

    # Strip ANSI escape codes
    ansi_pattern = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
    combined = ansi_pattern.sub('', combined)

    results = []
    seen = set()

    for line in combined.split('\n'):
        stripped = line.strip()
        if not stripped:
            continue

        # Only process individual test result lines (they contain ' > ' separator)
        if ' > ' not in stripped:
            continue

        # Skip suite/file summary lines that have parenthetical test counts
        if re.search(r'\(\d+\s+test', stripped):
            continue

        # Detect status and extract test name
        status = None
        name = None

        # PASSED: starts with ✓ or ✔
        if re.match(r'^[✓✔]', stripped):
            status = TestStatus.PASSED
            name = re.sub(r'^[✓✔]\s*', '', stripped)
        # FAILED: starts with × (U+00D7) or ✗ (U+2717) or ✘ (U+2718)
        elif re.match(r'^[×✗✘]', stripped):
            status = TestStatus.FAILED
            name = re.sub(r'^[×✗✘]\s*', '', stripped)
        # SKIPPED: starts with ↓ (U+2193) or → (U+2192)
        elif re.match(r'^[↓→]', stripped):
            status = TestStatus.SKIPPED
            name = re.sub(r'^[↓→]\s*', '', stripped)

        if status and name:
            # Remove optional trailing timing info like "123ms" or "1.2s"
            name = re.sub(r'\s+\d+(\.\d+)?\s*(ms|s)\s*$', '', name).strip()
            if name and name not in seen:
                results.append(TestResult(name=name, status=status))
                seen.add(name)

    return results

### Implement the parsing logic above ###
### DO NOT MODIFY THE CODE BELOW ###

def export_to_json(results: List[TestResult], output_path: Path) -> None:
    json_results = {
        'tests': [
            {'name': result.name, 'status': result.status.name} for result in results
        ]
    }
    with open(output_path, 'w') as f:
        json.dump(json_results, f, indent=2)

def main(stdout_path: Path, stderr_path: Path, output_path: Path) -> None:
    with open(stdout_path) as f:
        stdout_content = f.read()
    with open(stderr_path) as f:
        stderr_content = f.read()

    results = parse_test_output(stdout_content, stderr_content)
    export_to_json(results, output_path)

if __name__ == '__main__':
    if len(sys.argv) != 4:
        print('Usage: python parsing.py <stdout_file> <stderr_file> <output_json>')
        sys.exit(1)

    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
