"""hooks/vm_postBuild.sh: pkg is told to drop its download cache before the
update, so that the update and every later install do it. The update runs also
when that fails (the hook has `set -e`)."""
import subprocess
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / "hooks" / "vm_postBuild.sh"

# A shell function in place of the guest's command.
STUB = 'set -e\npkg() { echo "pkg $*"; [ "$1" = update ] || return %d; }\n'


class PostBuildPkgCacheTest(unittest.TestCase):
    def test_property_is_set_before_the_update(self):
        block = HOOK.read_text().split("\n# Let pkg drop its download cache ")[1]
        for rc in (0, 1):
            with self.subTest(rc=rc):
                done = subprocess.run(["sh", "-c", STUB % rc + "#" + block], stdout=subprocess.PIPE,
                                      universal_newlines=True, check=True)
                calls = [line for line in done.stdout.splitlines() if line.startswith("pkg ")]
                self.assertEqual(calls, [
                    "pkg set-property flush-content-cache-on-success True",
                    "pkg update"])


if __name__ == "__main__":
    unittest.main()
