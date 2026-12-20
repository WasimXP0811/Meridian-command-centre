import json, pathlib, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
class DataSmokeTests(unittest.TestCase):
 def test_demo_request_count(self):
  d=json.loads((ROOT/"data/inbox.json").read_text())
  self.assertEqual(len(d["requests"]),31)
 def test_policy_count(self):
  p=json.loads((ROOT/"data/policies.json").read_text())
  self.assertEqual(len(p),10)
 def test_required_files(self):
  for f in ["company.json","employees.csv","budgets_2026Q4.csv","vendors.csv","inbox.json","past_cases.csv","policies.json"]:
   self.assertTrue((ROOT/"data"/f).exists(),f)
if __name__=="__main__":unittest.main()
