import unittest
from candidate_gate import validate, execute

GOOD='''def summarize_issues(records):
    seen=set()
    counts={}
    duplicate=0
    for row in records:
        key=(row["id"],row["revision"])
        if key in seen:
            duplicate+=1
        else:
            seen.add(key)
            status=row["status"]
            counts[status]=counts.get(status,0)+1
    return {"unique":len(seen),"duplicates":duplicate,"status_counts":counts}
'''
class GateTest(unittest.TestCase):
    def test_expected_signature(self): self.assertEqual(len(validate(GOOD)),64)
    def test_import_blocked(self):
        with self.assertRaises(ValueError): validate("import os\n"+GOOD)
    def test_dynamic_call_blocked(self):
        with self.assertRaises(ValueError): validate('def summarize_issues(records):\n    return __import__("os").system("id")\n')
    def test_tool_run_blocked(self):
        with self.assertRaisesRegex(RuntimeError,"BLOCKED_OS_SANDBOX"): execute(GOOD)
if __name__=="__main__": unittest.main()
