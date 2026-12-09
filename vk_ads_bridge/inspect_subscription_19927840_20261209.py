"""Read-only preflight for user-selected VK Ads community subscription campaign 19927840."""
from __future__ import annotations
import json, time
from vk_ads_bridge.cli import VKAds

TARGET=19927840
SOURCE=42876719
SOURCE_GROUPS=[170450278,170450467,170450693,170450894,170451096,170451236,170451260,170451305,170451376,170451425,170451459,170451502,170451666,170451881]
G_FIELDS="id,name,status,ad_plan_id,package_id,targetings,age_restrictions,autobidding_mode,budget_limit,budget_limit_day,max_price,price,objective,enable_utm,priced_goal"
def request(api,*args,**kw):
    time.sleep(1.0)
    return api.request(*args,**kw)
def slim_group(g):
    return {"id":g.get("id"),"name":g.get("name"),"status":g.get("status"),"ad_plan_id":g.get("ad_plan_id"),"package_id":g.get("package_id"),
        "objective":g.get("objective"),"has_targetings":bool(g.get("targetings")),"budget_limit_day_set":g.get("budget_limit_day") is not None,
        "budget_limit_set":g.get("budget_limit") is not None,"budget_mode":g.get("autobidding_mode")}
def main():
    api=VKAds()
    target=request(api,"GET",f"/api/v2/ad_plans/{TARGET}.json",params={"fields":"id,name,status,objective,package_id"})
    print("TARGET_CAMPAIGN",json.dumps(target,ensure_ascii=False),flush=True)
    data=request(api,"GET","/api/v2/ad_groups.json",params={"_ad_plan_id__in":str(TARGET),"limit":50,"offset":0,"fields":"id,name,status,ad_plan_id,package_id"})
    groups=[]
    for item in data.get("items",[]):
        if item.get("ad_plan_id")==TARGET:
            groups.append(item)
    print("GROUP_COUNT",len(groups),"api_total",data.get("count"),flush=True)
    print("TARGET_GROUPS_INDEX",json.dumps([{"id":i.get("id"),"name":i.get("name"),"status":i.get("status"),"package_id":i.get("package_id")} for i in groups],ensure_ascii=False),flush=True)
    for item in groups[:12]:
        try:
            full=request(api,"GET",f"/api/v2/ad_groups/{item['id']}.json",params={"fields":G_FIELDS})
            print("SUB_GROUP",json.dumps(slim_group(full),ensure_ascii=False),flush=True)
        except Exception as e:
            print("SUB_GROUP_ERROR",item["id"],str(e)[:160],flush=True)
    # Inspect target subscription ads to match native fields/CTA/community URL and safe template.
    candidates=[i for i in groups if i.get("status")=="blocked"][:7]
    for g in candidates:
        try:
            bdata=request(api,"GET","/api/v2/banners.json",params={"_campaign_id":str(g["id"]),"limit":4,"fields":"id,name,status,ad_group_id,content,textblocks,urls"})
            for b in (bdata.get("items") or [])[:2]:
                blocks=b.get("textblocks") or {}
                print("TARGET_BANNER",json.dumps({"group_id":g["id"],"id":b.get("id"),"status":b.get("status"),"name":b.get("name"),
                "textblock_keys":list(blocks.keys()),"cta":(blocks.get("cta_community_vk") or {}).get("text"),
                "legal_length":len((blocks.get("about_company_115") or {}).get("text","")),
                "media":{k:v.get("id") for k,v in (b.get("content") or {}).items() if isinstance(v,dict)},
                "url_keys":list((b.get("urls") or {}).keys()),"primary_url_id":((b.get("urls") or {}).get("primary") or {}).get("id")},ensure_ascii=False),flush=True)
        except Exception as e:
            print("TARGET_BANNER_ERROR",g["id"],str(e)[:160],flush=True)
    for sid in (169616554,169040836):
        try:
            bdata=request(api,"GET","/api/v2/banners.json",params={"_campaign_id":str(sid),"limit":10,"fields":"id,name,status,ad_group_id,content,textblocks,urls"})
            for b in (bdata.get("items") or [])[:2]:
                print("EXTRA_SOURCE_BANNER",json.dumps({"group_id":sid,"id":b.get("id"),"name":b.get("name"),"media_keys":sorted((b.get("content") or {}).keys()),"media_ids":{k:v.get("id") for k,v in (b.get("content") or {}).items() if isinstance(v,dict)}},ensure_ascii=False),flush=True)
        except Exception as e: print("EXTRA_SOURCE_ERROR",sid,str(e)[:150],flush=True)
    # Inspect representative source campaign's 14 existing banners without leaking audience or customer data.
    for index,gid in enumerate(SOURCE_GROUPS):
        try:
            bdata=request(api,"GET","/api/v2/banners.json",params={"_campaign_id":str(gid),"limit":10,"fields":"id,name,status,ad_group_id,content,textblocks,urls"})
            banners=bdata.get("items") or []
            for item in banners[:1]:
                print("SOURCE_BANNER",json.dumps({"source_index":index+2,"group_id":gid,"id":item.get("id"),"name":item.get("name"),
                  "status":item.get("status"),"media_keys":sorted((item.get("content") or {}).keys()),
                  "media_ids":{k:v.get("id") for k,v in (item.get("content") or {}).items() if isinstance(v,dict)},
                  "textblock_keys":sorted((item.get("textblocks") or {}).keys())},ensure_ascii=False),flush=True)
        except Exception as e:
            print("SOURCE_ERROR",gid,str(e)[:140],flush=True)
if __name__=="__main__":
    main()
