from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import json,csv,sys
from datetime import datetime,timezone
from urllib.parse import urlparse
from .engine import evaluate,route_approver
BASE=Path(__file__).resolve().parent.parent
DATA=BASE/"data"; LOG=BASE/"logs"/"audit.jsonl"
def read_json(name,default):
    try:return json.loads((DATA/name).read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError):return default
def read_csv(name):
    try:
        with (DATA/name).open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
    except OSError:return []
def load():
    inbox=read_json("inbox.json",{"requests":[]})
    return {"company":read_json("company.json",{}),"requests":inbox.get("requests",[]),"vendors":read_csv("vendors.csv"),"employees":read_csv("employees.csv"),"budgets":read_csv("budgets_2026Q4.csv"),"policies":read_json("policies.json",[]),"cases":read_csv("past_cases.csv")}
def audit(event):
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a",encoding="utf-8") as f:f.write(json.dumps(event,ensure_ascii=False)+"\n")
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(BASE),**kw)
    def send_json(self,obj,status=200):
        b=json.dumps(obj).encode();self.send_response(status);self.send_header("Content-Type","application/json");self.send_header("Content-Length",str(len(b)));self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(b)
    def do_GET(self):
        path=urlparse(self.path).path
        d=load()
        if path=="/api/data":return self.send_json(d)
        if path.startswith("/api/request/"):
            rid=path.rsplit("/",1)[-1];r=next((x for x in d["requests"] if x["request_id"]==rid),None)
            if not r:return self.send_json({"error":"Request not found"},404)
            return self.send_json({"request":r,"intelligence":evaluate(r,d["budgets"],d["vendors"],d["requests"],d["policies"])})
        if path=="/api/audit":
            try:events=[json.loads(x) for x in LOG.read_text().splitlines() if x.strip()]
            except OSError:events=[]
            return self.send_json(events[-500:])
        if path=="/":self.path="/templates/index.html"
        return super().do_GET()
    def do_POST(self):
        path=urlparse(self.path).path
        try:payload=json.loads(self.rfile.read(int(self.headers.get("Content-Length",0)) or 0))
        except Exception:return self.send_json({"error":"Invalid JSON body"},400)
        d=load()
        if path=="/api/request/create":
            required=["requester","department","title","vendor","amount","justification"]
            if any(not str(payload.get(k,"")).strip() for k in required):return self.send_json({"error":"Please complete all required fields."},400)
            try:amount=float(payload.get("amount",0))
            except (TypeError,ValueError):return self.send_json({"error":"Amount must be a number."},400)
            if amount<=0:return self.send_json({"error":"Amount must be greater than zero."},400)
            seq=len(d["requests"])+1;rid=f"MR-2026-{seq:03d}"
            employee=next((e for e in d["employees"] if e.get("employee_name")==payload.get("requester")),{})
            req={"request_id":rid,"title":str(payload["title"]).strip(),"department":str(payload["department"]).strip(),"requester":str(payload["requester"]).strip(),"requester_id":employee.get("employee_id","EMP-DEMO"),"vendor":str(payload["vendor"]).strip(),"vendor_id":"","amount":amount,"priority":"Medium","status":"Pending","created_at":datetime.now(timezone.utc).date().isoformat(),"justification":str(payload["justification"]).strip(),"evidence":[],"evidence_complete":False,"approver_id":"","history":[{"action":"Submitted","actor":str(payload["requester"]).strip(),"at":datetime.now(timezone.utc).isoformat(),"reason":"Employee submitted a new purchase request."}]}
            d["requests"].append(req);(DATA/"inbox.json").write_text(json.dumps({"requests":d["requests"],"data_notice":read_json("inbox.json",{}).get("data_notice","")},indent=2),encoding="utf-8")
            audit({"request_id":rid,"from":"New","to":"Pending","action":"Submitted","actor":req["requester"],"at":datetime.now(timezone.utc).isoformat(),"reason":"New employee request submitted."})
            return self.send_json({"ok":True,"request":req},201)
        rid=payload.get("request_id");r=next((x for x in d["requests"] if x["request_id"]==rid),None)
        if path=="/api/import":
            return self.send_json({"error":"Import via README instructions: replace files in data/ then restart/reload."},400)
        if not r:return self.send_json({"error":"Request not found"},404)
        action=payload.get("action");reason=str(payload.get("reason","")).strip();actor=str(payload.get("actor","Demo Approver")).strip() or "Demo Approver"
        if action not in ("approve","reject","evidence"):return self.send_json({"error":"Unsupported action"},400)
        if action in ("reject","evidence") and not reason:return self.send_json({"error":"A reason is required"},400)
        intel=evaluate(r,d["budgets"],d["vendors"],d["requests"],d["policies"])
        if action=="approve" and intel["blocked"]:return self.send_json({"error":"Approval blocked by procurement policy checks. Resolve BLOCKED checks first.","checks":intel["checks"]},409)
        old=r["status"]
        if action=="approve":r["status"]="Approved"
        elif action=="reject":r["status"]="Rejected"
        else:r["status"]="Pending Evidence"
        entry={"action":action.title(),"actor":actor,"at":datetime.now(timezone.utc).isoformat(),"reason":reason or "Approved after human review."}
        r.setdefault("history",[]).append(entry)
        (DATA/"inbox.json").write_text(json.dumps({"requests":d["requests"],"data_notice":read_json("inbox.json",{}).get("data_notice","")},indent=2),encoding="utf-8")
        audit({"request_id":rid,"from":old,"to":r["status"],**entry})
        return self.send_json({"ok":True,"request":r})
def main():
    port=int(sys.argv[1]) if len(sys.argv)>1 else 8000
    print(f"MERIDIAN running at http://127.0.0.1:{port}  |  Ctrl+C to stop")
    ThreadingHTTPServer(("127.0.0.1",port),Handler).serve_forever()
if __name__=="__main__":main()
