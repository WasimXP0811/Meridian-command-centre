import re
from datetime import datetime, timedelta

def evaluate(req, budgets, vendors, requests, policies):
    checks=[]
    vendor=next((v for v in vendors if v["vendor_id"]==req.get("vendor_id")),None)
    def add(pid,status,why,next_action):
        p=next((x for x in policies if x["id"]==pid),{})
        checks.append({"policy":pid,"title":p.get("title",pid),"status":status,"explanation":why,"next_action":next_action})
    if not vendor: add("P01","BLOCKED","Vendor ID is not present in the vendor register.","Select a registered vendor.")
    elif vendor["status"].lower()=="blacklisted": add("P01","BLOCKED",f'{vendor["vendor_name"]} is blacklisted.',"Choose an eligible vendor.")
    elif vendor["status"].lower()!="approved": add("P01","WARNING",f'{vendor["vendor_name"]} is {vendor["status"].lower()}.',"Complete vendor onboarding before commitment.")
    else: add("P01","PASS","Vendor is approved in the register.","No action required.")
    amount=float(req.get("amount",0) or 0)
    quotes=len(req.get("evidence",[]))
    if amount>100000 and quotes<3:add("P02","WARNING",f"Amount ₹{amount:,.0f} exceeds ₹1,00,000; {quotes} evidence item(s) recorded, fewer than three quotations.","Attach three comparable quotations or document an approved exception.")
    else:add("P02","PASS","Quotation threshold is not triggered or evidence count is sufficient.","No action required.")
    budget=next((b for b in budgets if b["department"]==req.get("department")),None)
    if budget:
        remaining=float(budget["budget"])-float(budget["committed"])
        if amount>remaining:add("P03","BLOCKED",f"Request exceeds current remaining budget of ₹{remaining:,.0f}.","Reduce, reallocate or obtain budget approval.")
        elif amount>remaining*.8:add("P03","WARNING",f"Request consumes a large share of remaining budget (₹{remaining:,.0f}).","Confirm forecast and budget owner approval.")
        else:add("P03","PASS",f"Request fits within remaining budget of ₹{remaining:,.0f}.","No action required.")
    else:add("P03","WARNING","No department budget row found.","Load or correct department budget.")
    if amount>500000:add("P04","WARNING","Amount is above the demo senior-authority review threshold of ₹5,00,000.","Route to senior financial authority.")
    else:add("P04","PASS","No senior-authority threshold is triggered by the demo rule.","Confirm the official delegation matrix.")
    similar=[x for x in requests if x["request_id"]!=req["request_id"] and x.get("vendor_id")==req.get("vendor_id") and x.get("department")==req.get("department") and abs(float(x.get("amount",0))-amount)<=max(10000,amount*.1)]
    add("P05","WARNING" if similar else "PASS",f"Found {len(similar)} similar vendor/department/amount request(s)." if similar else "No close vendor, department and amount match found.","Review "+", ".join(x["request_id"] for x in similar[:4]) if similar else "No action required.")
    add("P06","WARNING" if len(similar)>=2 else "PASS","Multiple related requests may indicate threshold splitting." if len(similar)>=2 else "No strong split pattern identified.","Aggregate related purchases and inspect approval thresholds." if len(similar)>=2 else "No action required.")
    add("P07","BLOCKED" if req.get("requester_id")==req.get("approver_id") else "PASS","Requester and approver are the same person." if req.get("requester_id")==req.get("approver_id") else "Requester and assigned approver are different.","Assign an independent approver." if req.get("requester_id")==req.get("approver_id") else "No action required.")
    complete=bool(req.get("evidence_complete")) and bool(req.get("justification"))
    add("P08","PASS" if complete else "WARNING","Justification and evidence are recorded." if complete else "Justification or supporting evidence is missing/incomplete.","Attach supporting evidence and complete the justification.")
    add("P09","WARNING","Receiving confirmation is not recorded at request stage.","Attach goods receipt or service acceptance before payment.")
    add("P10","PASS","Workflow decisions are recorded with actor, timestamp and reason.","No action required.")
    rank={"PASS":0,"WARNING":1,"BLOCKED":2}
    score=max(0,100-sum(18 if c["status"]=="BLOCKED" else 7 if c["status"]=="WARNING" else 0 for c in checks))
    return {"checks":checks,"score":score,"risk":"High" if score<55 else "Moderate" if score<80 else "Low","blocked":any(c["status"]=="BLOCKED" for c in checks)}

def route_approver(employee_id, employees):
    emp=next((e for e in employees if e["employee_id"]==employee_id),None)
    if emp and str(emp.get("on_leave","")).lower()=="true":
        return emp.get("delegate_id") or emp.get("manager_id"),"Assigned approver is on leave; routed to recorded delegate."
    return employee_id,"Assigned approver is active or leave status is unavailable."
