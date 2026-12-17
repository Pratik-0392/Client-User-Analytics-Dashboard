"""Creates fully synthetic data for the dashboard. Run: python generate_dummy_data.py"""
import random
from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd

random.seed(42)
OUT = Path(__file__).parent / "data"
OUT.mkdir(exist_ok=True)
NOW = datetime(2026, 12, 1)
STATES = ["Maharashtra", "Delhi", "Karnataka", "Gujarat", "Tamil Nadu", "Telangana"]
PAGES = ["/home", "/projects", "/search", "/reports", "/export", "/profile", "/contacts", "/analytics", "/alerts", "/settings", "/help", "/map"]
ago = lambda lo, hi: NOW - timedelta(days=random.randint(lo, hi), seconds=random.randint(0, 86399))

users, subs, uid = [], [], 1000
for i in range(1, 101):
    cid, name = 5000 + i, f"Demo Company {i:03d}"
    site = f"https://company{i:03d}.example.com"
    end = NOW + timedelta(days=random.randint(-400, 500))
    start = end - timedelta(days=365)
    n = random.randint(1, 10)
    mine = []
    for _ in range(n):
        uid += 1
        logged = random.random() < 0.7
        last = ago(0, 90) if logged else None
        status = "Expired" if end < NOW else "Expiring Soon" if (end - NOW).days <= 30 else "Active"
        mine.append(dict(
            company_id=cid, subscriber_name=name, website=site, subscriber_id=uid, user_id=uid,
            user_name=f"User {uid}", email=f"user{uid}@example.com", mobile=f"DUMMY-{uid}",
            role="Super admin" if random.random() < 0.03 else "Subscriber", account_active=1,
            profile_status="Active", subscription_start=start, subscription_end=end,
            DESIGNATION=random.choice(["Manager", "Executive", "Analyst", "Director"]),
            USER_GENDER=random.choice(["Male", "Female"]), subscription_status=status,
            last_login=last, days_since_last_login=(NOW - last).days if last else None,
            login_count=random.randint(1, 80) if logged else 0,
            login_status="Logged In" if logged else "Never Logged In",
            password_expiry=NOW + timedelta(days=random.randint(-120, 365)),
            user_created_on=start + timedelta(days=random.randint(0, 30)),
            export_excel=random.randint(0, 1), export_excel_count=random.randint(0, 20),
            daily_export_limit=100, weekly_export_limit=500,
            crm_access=int(random.random() < 0.2), STATE=random.choice(STATES), ADDRESS="Demo address"))
    users += mine
    active = sum(u["login_count"] > 0 for u in mine)
    subs.append({"company_id": cid, "Subscriber": name, "website": site, "Licensed Users": n,
                 "Active Users": active, "Inactive Users": n - active,
                 "Subscription Start": start, "Subscription End": end,
                 "Last Login": max((u["last_login"] for u in mine if u["last_login"]), default=None),
                 "Total Login Count": sum(u["login_count"] for u in mine)})

keys = ["company_id", "subscriber_name", "user_id", "user_name", "email"]
live = [u for u in users if u["login_count"]]
weights = [random.paretovariate(1.5) for _ in live]

activity = []
for i, u in enumerate(random.choices(live, weights, k=10000), 1):
    start = ago(0, 364)
    secs = min(int(random.expovariate(1 / 180)), 3600)
    activity.append({**{k: u[k] for k in keys}, "login_id": 40000 + i // 8,
        "session_id": f"session-{i // 8}", "ip_address": f"192.0.2.{random.randint(1, 254)}",
        "geo_address": u["STATE"], "activity_id": 100000 + i, "page_name": random.choice(PAGES),
        "start_time": start, "end_time": start + timedelta(seconds=secs),
        "duration_seconds": secs, "duration_minutes": round(secs / 60, 2),
        "activity_date": start.date(), "activity_time": start.time(), "activity_day": start.strftime("%A"),
        "activity_period": ["Night", "Morning", "Afternoon", "Evening"][start.hour // 6], "session_active": 0})

exports = []
for i, u in enumerate(random.choices(live, weights, k=300), 1):
    at = ago(0, 364)
    rows, secs = random.randint(20, 5000), random.randint(2, 90)
    mb = round(rows * 0.0004, 3)
    exports.append({**{k: u[k] for k in keys}, "export_id": i, "file_name": f"export_{i:04d}.xlsx",
        "export_type": random.choice(["Excel", "CSV", "PDF"]), "template_name": "Standard",
        "status": "completed", "location_type": "projects", "row_count": rows, "column_count": 12,
        "project_counts": rows, "file_size": int(mb * 1048576), "file_size_mb": mb,
        "has_contacts": random.randint(0, 1), "download_count": random.randint(0, 5),
        "created_at": at, "started_at": at, "completed_at": at + timedelta(seconds=secs), "failed_at": None,
        "export_duration_seconds": secs, "export_date": at.date(), "export_time": at.time(),
        "export_day": at.strftime("%A"), "selected_fields": "name,city,stage", "export_size": "Small",
        "download_risk": "Low", "contact_data": "No"})

with pd.ExcelWriter(OUT / "Subscriber.xlsx") as w:
    pd.DataFrame(subs).to_excel(w, sheet_name="Subscriber", index=False)
    pd.DataFrame(activity).to_excel(w, sheet_name="User activity", index=False)
pd.DataFrame(exports).to_excel(OUT / "User Activities.xlsx", sheet_name="Export Details", index=False)
pd.DataFrame(users).to_excel(OUT / "USER INFO.xlsx", sheet_name="USER INFO", index=False)
print(len(subs), "companies,", len(users), "users,", len(activity), "activities,", len(exports), "exports")
