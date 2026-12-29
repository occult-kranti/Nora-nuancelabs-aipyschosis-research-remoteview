"""Disposable, local-only regression tests. No access to study keys or photographs."""
from contextlib import redirect_stdout
import csv
import io
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

from cryptography.exceptions import InvalidTag

from vault import canonical, digest, parse, reveal, seal


class CustodyTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        folder = Path(tmp.name)
        private = folder / "private"
        private.mkdir()
        self.args = SimpleNamespace(
            vault=folder / "fixture.json", secret=private / "fixture.key",
            plan=folder / "plan.json", responses=folder / "responses.json",
            judging=folder / "judging.json", out=private / "fixture-map.json")
        a = self.args
        ids = [str(100000 + i) for i in range(200)]
        codes, manifest = folder / "ids.json", folder / "credits.csv"
        codes.write_bytes(canonical(ids))
        with manifest.open("w", newline="", encoding="utf-8") as out:
            writer = csv.writer(out)
            writer.writerow(["trial_id", "slot", "sha256_jpeg"])
            for code in ids:
                for letter in "ABCDE":
                    writer.writerow([code, letter, digest((code + letter).encode())])
        with redirect_stdout(io.StringIO()):
            seal(codes, manifest, a.vault, a.secret)
        self.info = parse(a.vault.read_bytes())
        plan, rows, ranks = [], [], {}
        for i, code in enumerate(ids):
            for persona in ("Nora", "Emma"):
                seq = len(rows) + 1
                alias = f"fixture-{seq}"
                plan.append(dict(id=code, seq=seq, persona=persona,
                                 mode="Analyze" if i < 100 else "Intuitive",
                                 alias=alias, display="EDCBA"))
                rows.append(dict(seq=seq, response="test only", source="synthetic fixture", status="response"))
                ranks[alias] = "12345"
        rows[2].update(response="", status="silence")
        rows[4].update(response="", status="refusal")
        self.plan, self.rows, self.ranks = plan, rows, ranks

    def freeze(self):
        a = self.args
        a.plan.write_bytes(canonical(self.plan))
        record = dict(plan_sha256=digest(a.plan.read_bytes()),
                      commitment=self.info["commitment"], rows=self.rows)
        a.responses.write_bytes(canonical(record))
        a.judging.write_bytes(canonical(dict(
            responses_sha256=digest(a.responses.read_bytes()), ranks=self.ranks)))

    def test_release(self):
        self.freeze()
        with redirect_stdout(io.StringIO()):
            reveal(self.args)
        self.assertEqual(digest(self.args.out.read_bytes()), self.info["commitment"])
        with self.assertRaises(FileExistsError):
            reveal(self.args)

    def test_undelivered(self):
        self.rows[8]["status"] = "undelivered"
        self.freeze()
        with self.assertRaises(ValueError):
            reveal(self.args)
        self.assertFalse(self.args.out.exists())

    def test_missing_rank(self):
        self.ranks.popitem()
        self.freeze()
        with self.assertRaises(ValueError):
            reveal(self.args)
        self.assertFalse(self.args.out.exists())

    def test_response_lock(self):
        self.freeze()
        with self.args.responses.open("ab") as dest:
            dest.write(b"\n")
        with self.assertRaises(ValueError):
            reveal(self.args)
        self.assertFalse(self.args.out.exists())

    def test_authenticated_metadata(self):
        self.freeze()
        self.info["purpose"] = "altered"
        self.args.vault.write_bytes(canonical(self.info))
        with self.assertRaises(InvalidTag):
            reveal(self.args)
        self.assertFalse(self.args.out.exists())


if __name__ == "__main__":
    unittest.main()
