#!/usr/bin/env python3
"""ITALIAN SUNRISE: create 15 STOPPED VK Ads subscription ad groups in campaign 19927840.
Uses previously uploaded original fashion creative media IDs. Does not enable ads or modify existing campaigns/groups.
"""
from __future__ import annotations
import json
import os
from pathlib import Path
import re
import sys
import time

from vk_ads_bridge.cli import VKAds, IntegrationError, positive_id, require
from vk_ads_bridge.one_ad_group import GROUP_FIELDS, COPY_FIELDS, EXPECTED_ASSETS

TARGET=19927840
TEMPLATE=138188840
PACKAGE=3122
SOURCE_BANNERS=[
    254906331,254906541,254906795,254907022,254907230,
    254907377,254907430,254907490,254907618,254907696,
    254907741,254907799,254907984,254908207,253980076,
]
DATE="09.12.2026"
COMMUNITY="https://vk.ru/italiansunrise_sochi"
ROOT=Path("vkads-receipts/italian-subscriptions-19927840-20261209")
# Fifteen different, truthful reasons to FOLLOW the VK community, not message a manager.
COPY=[
 ("Что нового из Италии?", "любите находить интересную одежду не в последний момент? в нашем сообществе можно следить за моделями, которые мы привозим из италии.\n\nподпишитесь, чтобы знакомиться с новыми поступлениями в своей ленте."),
 ("Выбирайте без спешки", "покупка одежды не должна быть решением за пять секунд. присмотритесь к ассортименту, сравните фасоны и возвращайтесь, когда появится желание обновить гардероб.\n\nвступайте в сообщество — выбирайте в своём темпе."),
 ("Одного фото мало?", "по одному снимку сложно оценить силуэт и детали одежды. в публикациях сообщества можно увидеть модели и узнать о них больше.\n\nподпишитесь, чтобы рассматривать вещи внимательнее, а не угадывать по рекламе."),
 ("Не просто базовая вещь", "даже привычная одежда может выглядеть интереснее благодаря крою и деталям. не обязательно полностью менять гардероб, чтобы попробовать другое сочетание.\n\nприсоединяйтесь к сообществу за идеями для повседневных образов."),
 ("Ваш стиль — ваш выбор", "классика, выразительные детали или спокойные образы? не обязательно выбирать что-то одно — настроение может меняться.\n\nподписывайтесь на italian sunrise, чтобы находить вещи под разное настроение."),
 ("Когда важна посадка", "нравится вещь, но сомневаетесь, какой размер подойдёт? мы можем помочь дистанционно снять мерки и выбрать размер, если модель заинтересует.\n\nсохраните наше сообщество подпиской, чтобы знать, куда обратиться за помощью."),
 ("Красиво — а сколько стоит?", "впечатление от образа и его цена не всегда совпадают. сравнивать лучше не догадки, а конкретные вещи и их стоимость.\n\nзагляните в сообщество и подпишитесь, чтобы знакомиться с моделями и ценами."),
 ("Меньше вещей, больше образов", "иногда интереснее найти одну вещь для нескольких сочетаний, чем без конца покупать новое. важно понимать, с чем вы будете её носить.\n\nоставайтесь с нами: подписка поможет возвращаться к идеям для гардероба."),
 ("Цвет меняет всё", "один и тот же фасон может создавать совершенно разное впечатление в зависимости от цвета. иногда именно оттенок становится главным акцентом.\n\nподпишитесь и наблюдайте за разными цветами и моделями в наших публикациях."),
 ("А что надеть завтра?", "знакомая ситуация: одежда есть, а сочетание не складывается? иногда достаточно одной удачной идеи, чтобы взглянуть на привычные вещи иначе.\n\nприсоединяйтесь к сообществу и ищите вдохновение для своих образов."),
 ("Не только по праздникам", "хочется, чтобы красивая одежда подходила не только для особых случаев. для прогулки, работы и встреч нужны разные сочетания.\n\nподпишитесь на сообщество и присматривайте модели для разных ситуаций."),
 ("Что сейчас в коллекции?", "в рекламе невозможно показать весь ассортимент. в сообществе italian sunrise можно познакомиться с другими вещами, которые мы публикуем.\n\nвступайте, чтобы видеть больше, чем помещается в одном объявлении."),
 ("Сначала смотрим на состав", "красивый силуэт — ещё не всё. материал, фактура и особенности ухода тоже влияют на выбор одежды.\n\nподпишитесь на сообщество, чтобы изучать информацию о моделях и задавать вопросы о деталях."),
 ("Когда не как у всех", "надоели одинаковые фасоны? иногда хочется вещи с характером, которая выражает собственный вкус.\n\nприсоединяйтесь к italian sunrise — знакомьтесь с необычными деталями и новыми образами."),
 ("Просто присмотритесь", "не обязательно покупать прямо сейчас. можно сначала познакомиться с магазином, посмотреть вещи, цены и стиль нашей коллекции.\n\nесли вам близка итальянская одежда — подпишитесь и оставайтесь с нами."),
]

class GentleAPI(VKAds):
    def request(self, method, path, *, params=None, json_body=None, data=None, files=None):
        # VK Ads rate limit; do not retry non-idempotent POSTs.
        for attempt in range(5):
            time.sleep(1.25)
            try:
                return super().request(method,path,params=params,json_body=json_body,data=data,files=files)
            except IntegrationError as exc:
                transient=any(k in str(exc) for k in ("HTTP 429","HTTP 500","HTTP 502","HTTP 503"))
                if method!="GET" or not transient or attempt==4:
                    raise
                time.sleep(6+6*attempt)

def existing_names(api):
    names=set()
    for page in range(10):
        data=api.request("GET","/api/v2/ad_groups.json",params={
            "_ad_plan_id__in":str(TARGET),"limit":50,"offset":page*50,
            "fields":"id,name,ad_plan_id,status"})
        items=data.get("items")
        require(isinstance(items,list),"Cannot inspect existing groups")
        for item in items:
            if item.get("ad_plan_id")==TARGET:
                names.add(item.get("name"))
        if len(items)<50:
            break
    return names

def source_media(api,banner_id):
    b=api.request("GET",f"/api/v2/banners/{banner_id}.json",params={
        "fields":"id,name,status,content,textblocks,ad_group_id"})
    require(b.get("id")==banner_id,"Unexpected source banner id")
    content=b.get("content") or {}
    require(set(content)==set(EXPECTED_ASSETS),"Source banner must have four main original images and icon")
    out={}
    for role in EXPECTED_ASSETS:
        meta=content.get(role)
        require(isinstance(meta,dict),"Source image metadata missing")
        out[role]={"id":positive_id(meta.get("id"),role)}
    return {"id":banner_id,"media":out,"name":b.get("name")}

def main():
    report={"campaign_id":TARGET,"template_group_id":TEMPLATE,
            "status":"blocked","expected":15,"created":[],"completed":False,
            "activation_attempted":False,"source_banners":SOURCE_BANNERS}
    ROOT.mkdir(parents=True,exist_ok=True)
    outfile=ROOT/"report.json"
    def save():
        outfile.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    save()
    require(os.getenv("VK_ADS_ACCESS_TOKEN"),"Missing token (secret)")
    require(os.getenv("VK_ADS_SUBSCRIBE_UPLOAD_CONFIRM")=="CREATE_15_BLOCKED_SUBSCRIPTIONS",
            "No owner confirmation; no changes")
    assert len(SOURCE_BANNERS)==len(COPY)==15
    api=GentleAPI()
    plan=api.request("GET",f"/api/v2/ad_plans/{TARGET}.json",
                     params={"fields":"id,name,status,objective,package_id"})
    require(plan.get("id")==TARGET and plan.get("package_id")==PACKAGE and
            plan.get("objective")=="socialengagement" and plan.get("status")=="blocked",
            "Target is not the expected blocked community-subscription campaign")
    template=api.request("GET",f"/api/v2/ad_groups/{TEMPLATE}.json",params={"fields":GROUP_FIELDS})
    require(template.get("id")==TEMPLATE and template.get("ad_plan_id")==TARGET and
            template.get("package_id")==PACKAGE and template.get("status")=="blocked",
            "Selected subscription group not blocked or outside target campaign")
    require(isinstance(template.get("targetings"),dict) and bool(template.get("targetings")),
            "No targeting settings in template")
    require(template.get("budget_limit_day") is not None and template.get("budget_limit") is None,
            "Target group daily budget not configured as expected")
    orig=api.request("GET","/api/v2/banners.json",params={
        "_campaign_id":str(TEMPLATE),"limit":5,"fields":"id,status,urls,textblocks"})
    banners=orig.get("items") or []
    require(len(banners)>0,"No native subscription ad in source template")
    banner=banners[0]
    tb=banner.get("textblocks") or {}
    require((tb.get("cta_community_vk") or {}).get("text")=="signUp",
            "Subscription group CTA is not signUp")
    legal=(tb.get("about_company_115") or {}).get("text")
    require(isinstance(legal,str) and 0<len(legal)<=115,
            "Cannot reuse verified legal advertiser disclosure")
    # Use the exact ITALIAN SUNRISE group, not a possibly unrelated old URL.
    urlid=api.register_url(COMMUNITY)
    require(urlid>0,"Cannot register/verify ITALIAN SUNRISE landing URL")
    originals=[source_media(api,i) for i in SOURCE_BANNERS]
    require(len({x["media"]["image_600x600"]["id"] for x in originals})==15,
            "Not 15 visually distinct original creative sources")
    existing=existing_names(api)
    jobs=[]
    for ix,(source,(title,copy)) in enumerate(zip(originals,COPY),1):
        require(0<len(title)<=40 and 0<len(copy)<=2000,
                f"Invalid ad text/title {ix}")
        require(any(term in copy for term in ("подпиш", "подпис", "сообществ", "присоедин", "вступа", "оставайтесь")),
                f"Missing subscription reason {ix}")
        groupname=f"{DATE} | Подписка | {ix:02d} | {title} | исходный баннер {source['id']}"
        require(len(groupname)<=150,"Group name too long")
        require(groupname not in existing,
                f"Duplicate group already present: {groupname}")
        jobs.append({"number":ix,"source":source,"title":title,"text":copy,
                     "groupname":groupname})
    print("PREFLIGHT_OK",json.dumps({"target":TARGET,"package":PACKAGE,"template":TEMPLATE,
            "ad_count":len(jobs),"formats":4,"different_media":15,
            "new_status":"blocked","target_existing_groups":len(existing)},ensure_ascii=False),flush=True)
    for job in jobs:
        ix=job["number"]
        blocks={
            "text_2000":{"text":job["text"]},
            "title_40_vkads":{"text":job["title"]},
            "about_company_115":{"text":legal},
            "cta_community_vk":{"text":"signUp"}
        }
        ad={"name":f"ITALIAN SUNRISE | Подписка {DATE} | {ix:02d} | {job['title']}"[:150],
            "status":"blocked","urls":{"primary":{"id":urlid}},
            "content":job["source"]["media"],"textblocks":blocks}
        payload={"ad_plan_id":TARGET,"name":job["groupname"],
                 "status":"blocked","package_id":PACKAGE,"banners":[ad]}
        for key in COPY_FIELDS:
            v=template.get(key)
            if v is not None:
                payload[key]=v
        # Security: ensure no existing ad state altered; all creation blocked.
        payload["status"]="blocked"
        require(ad["status"]=="blocked" and payload["status"]=="blocked","Unexpected active status")
        print("CREATE_START",ix,job["title"],flush=True)
        # Receipt written *before* POST to show potential partial operations.
        record={"number":ix,"source_banner":job["source"]["id"],
                "name":job["groupname"],"submitted":False,"verified":False}
        report["created"].append(record)
        save()
        res=api.request("POST","/api/v2/ad_groups.json",json_body=payload)
        gid=positive_id(res.get("id"),"new group id")
        record.update({"submitted":True,"group_id":gid})
        save()
        created=api.request("GET",f"/api/v2/ad_groups/{gid}.json",params={
            "fields":"id,ad_plan_id,package_id,status,budget_limit_day,budget_limit"})
        require(created.get("ad_plan_id")==TARGET and created.get("package_id")==PACKAGE and created.get("status")=="blocked",
                "New group not correctly stopped/targeted")
        require(created.get("budget_limit_day")==template["budget_limit_day"] and
                created.get("budget_limit") is None,
                "Group budget differs from target template")
        bres=res.get("banners") or []
        require(len(bres)==1,"New ad missing in POST response")
        bid=positive_id(bres[0].get("id"),"new banner id")
        record["banner_id"]=bid
        save()
        read=api.request("GET",f"/api/v2/banners/{bid}.json",params={
            "fields":"id,status,content,textblocks,ad_group_id,urls"})
        require(read.get("status")=="blocked","New subscription ad not blocked")
        require(all(((read.get("content") or {}).get(k) or {}).get("id")==v["id"]
                    for k,v in job["source"]["media"].items()),"Media IDs not saved")
        require(((read.get("textblocks") or {}).get("cta_community_vk") or {}).get("text")=="signUp",
                "Subscription CTA was not saved")
        require(((read.get("textblocks") or {}).get("text_2000") or {}).get("text")==job["text"],
                "Ad text differs from requested")
        record["verified"]=True
        record["status"]="blocked"
        record["four_formats"]=True
        save()
        print("CREATE_SUCCESS",ix,"group",gid,"banner",bid,"blocked yes",flush=True)
    report["completed"]=True
    save()
    print("FINAL_RESULT",json.dumps({"created_verified":sum(r["verified"] for r in report["created"]),
                                    "expected":15,"campaign":TARGET,"activated":False},
                                    ensure_ascii=False),flush=True)
    return 0

if __name__=="__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        # Keep report already saved; do not retry POST if outcome uncertain.
        print("BATCH_ERROR",type(exc).__name__,str(exc)[:350],file=sys.stderr,flush=True)
        sys.exit(1)
