import json, unittest
from datetime import datetime, timedelta, timezone
from preserve_candidates import parse_snapshot, PREFIX
NOW=datetime(2026,12,24,2,27,tzinfo=timezone.utc)
def snapshot():
    return dict(checkedAt=(NOW-timedelta(hours=2)).isoformat(),items=[dict(title="Candidate",url="https://arxiv.org/abs/2612.12345"),dict(title="Known",url="https://arxiv.org/abs/2612.12346")],paperSourceFailures=[],modelCards=[dict(vendor="Qwen",title="Qwen2",url="https://huggingface.co/Qwen/Qwen2",date="2026-12-23")],modelSources=1,modelSourceFailures=[],modelReleases=[dict(vendor="Qwen",title="Qwen2",url="https://github.com/QwenLM/Qwen/releases/tag/v2",date="2026-12-23")],modelReleaseSources=1,modelReleaseSourceFailures=[])
def body(x):return (PREFIX+json.dumps(x)+";").encode()
class PreserveTests(unittest.TestCase):
    def test_valid_and_known_filter(self):
        d=snapshot()
        result=parse_snapshot(body(d),{"2612.12346"},NOW)
        self.assertEqual(result["checkedAt"],d["checkedAt"])
        self.assertEqual(result["items"],d["items"][:1])
        self.assertEqual(result["modelCards"],d["modelCards"])
    def test_null_and_script_injection(self):
        for b in [body(None),body(snapshot())+b"alert(1);",b"<html>"]:
            with self.assertRaises(ValueError):parse_snapshot(b,set(),NOW)
    def test_time_bounds(self):
        for ts in [NOW+timedelta(seconds=1),NOW-timedelta(hours=4,seconds=1)]:
            d=snapshot();d["checkedAt"]=ts.isoformat()
            with self.assertRaises(ValueError):parse_snapshot(body(d),set(),NOW)
    def test_untrusted_url(self):
        d=snapshot();d["modelCards"][0]["url"]="https://huggingface.co.evil.test/weights"
        with self.assertRaises(ValueError):parse_snapshot(body(d),set(),NOW)
    def test_unknown_fields(self):
        d=snapshot();d["arbitraryCode"]="evil"
        with self.assertRaises(ValueError):parse_snapshot(body(d),set(),NOW)
    def test_oversize(self):
        with self.assertRaises(ValueError):parse_snapshot(b"x"*1000001,set(),NOW)
if __name__=="__main__":unittest.main()
