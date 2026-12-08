"""Read-only, aggregate VK Ads audit of ITALIAN SUNRISE message CTA.
No personal, group names, targeting, budgets, or creative bodies printed.
"""
from __future__ import annotations
import os,json,time
from collections import Counter
import requests

API="https://ads.vk.com/api/v2"
ids=[42378407,42876719]
token=os.getenv("VK_ADS_ACCESS_TOKEN","").removeprefix("Bearer ").strip()
if not token: raise SystemExit("ERROR: VK Ads secret unavailable")
ses=requests.Session()
ses.headers["Authorization"]="Bearer "+token
def get(path,params):
    for attempt in range(5):
        try:
            resp=ses.get(API+path,params=params,timeout=35)
            if resp.status_code in (429,500,502,503,504):
                time.sleep(2+attempt*3);continue
            if resp.status_code>=400:
                print("ERR",path,"HTTP",resp.status_code)
                return None
            return resp.json()
        except requests.RequestException:
            if attempt==4:return None
            time.sleep(2+attempt*2)
    return None

def vals(v):
    if not isinstance(v,dict):return {}
    return {k:v.get(k) for k in ("shows","clicks","goals","spent","cpm","cpc","cpa","ctr","cr") if k in v}
def meta(v):
    if not isinstance(v,dict):return {}
    out={}
    for k,item in v.items():
        if isinstance(item,dict):
            out[k]={q:item.get(q) for q in ["messages","message","conversations","leads","goals","joins","likes","shares"] if q in item}
    return out

print("READ_ONLY VK_ADS ITALIAN SUNRISE 2026-11-20..2026-12-08")
for cid in ids:
    obj=get(f"/ad_plans/{cid}.json",{"fields":"id,status"})
    print("campaign",cid,"status",obj.get("status") if isinstance(obj,dict) else "unavailable")
    rows=get("/ad_groups.json",{"_ad_plan_id__in":str(cid),"fields":"id,ad_plan_id,status,package_id","limit":50,"offset":0})
    counts=Counter()
    pages=0
    while isinstance(rows,dict):
        items=rows.get("items",[])
        if not isinstance(items,list):break
        for g in items:
            if g.get("ad_plan_id")==cid:counts[g.get("status","unknown")]+=1
        pages+=1
        if len(items)<50 or pages>=8:break
        rows=get("/ad_groups.json",{"_ad_plan_id__in":str(cid),"fields":"id,ad_plan_id,status,package_id","limit":50,"offset":pages*50})
        time.sleep(0.7)
    print("group_statuses",cid,dict(counts))
    st=get("/statistics/campaigns/day.json",{
       "id":str(cid),"date_from":"2026-11-20","date_to":"2026-12-08",
       "metrics":"all","attribution":"impression"
    })
    if isinstance(st,dict):
        print("STAT",cid,"top_keys",list(st.keys())[:12])
        items=st.get("items",[])
        if isinstance(items,list):
            print("ITEM_COUNT",cid,len(items))
            for entry in items[:1]:
                total=entry.get("total",{})
                print("TOTAL",cid,"types",list(total.keys()) if isinstance(total,dict) else type(total).__name__)
                if isinstance(total,dict):
                    print("BASE",cid,vals(total.get("base")))
                    print("EVENTS",cid,{k:v for k,v in (total.get("events",{}) if isinstance(total.get("events"),dict) else {}).items() if k in ["joins","moving_into_group","opening_post","messages","likes","comments"]})
                    print("GOALS",cid,{k:v for k,v in total.items() if any(t in k.lower() for t in ["messag","conversion","goal"]) and isinstance(v,(dict,int,float))})
                print("DAYS_WITH_ROWS",cid,len(entry.get("rows",[])) if isinstance(entry.get("rows"),list) else "unknown")
        top=st.get("total")
        print("TOP_TOTAL_SHAPE",cid,type(top).__name__,list(top.keys()) if isinstance(top,dict) else (len(top) if isinstance(top,list) else None))
        if isinstance(top,dict):
            print("TOP_TOTAL_BASE",cid,vals(top.get("base")))
            print("TOP_TOTAL_OTHER",cid,{k:vals(v) if k=="base" else list(v.keys())[:15] for k,v in top.items() if isinstance(v,dict)})
    else:
        print("STAT_UNAVAILABLE",cid)
    time.sleep(0.8)

for cid in ids:
    s=get("/statistics/campaigns/summary.json",{"id":str(cid),"metrics":"base"})
    if s is None:
        print("SUMMARY_UNAVAILABLE",cid)
    else:
        print("SUMMARY_KEYS",cid,list(s.keys())[:10])
        print("SUMMARY_ITEM_COUNT",cid,len(s.get("items",[])) if isinstance(s.get("items"),list) else "n/a")
        top=s.get("total")
        print("SUMMARY_TOTAL_TYPE",cid,type(top).__name__)
        if isinstance(top,dict):
            print("SUMMARY_TOTAL_BASE",cid,vals(top.get("base")))
