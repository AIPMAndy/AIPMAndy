#!/usr/bin/env python3
"""Read-only audit of rendered contact entries on public owned Pages routes."""
import asyncio, base64, csv, json, re
from datetime import datetime, timezone
from urllib.parse import urlsplit, urlunsplit, quote
from pathlib import Path
from scripts.portfolio_live_audit import api_json, public_inventory, public_fetch, sitemap_paths, targets, own_url, ROOT

BRAND_LINKS={"personal":"https://metaver.vip/","company":"https://www.a6no1.cn/","service":"https://metaver.vip/services"}
WECHAT=re.compile(r"(?:微信(?:号)?|WeChat)[\s:：·|/（(Vv-]{0,24}AIPMAndy\b|\bAIPMAndy[\s:：·|/）)Vv-]{0,24}(?:微信(?:号)?|WeChat)",re.I)
SAFE=re.compile(r"^[A-Za-z0-9._/-]*$")
def route(value):
    if not isinstance(value,str) or not own_url(value):return None
    u=urlsplit(value); path=u.path or "/"
    if not SAFE.fullmatch(path) or any(p in (".","..") for p in path.split("/")):return None
    if path!="/" and not path.endswith("/") and not path.lower().endswith(".html"):return None
    return urlunsplit(("https",u.netloc,path,"",""))
def exact(value,wanted):
    try:
        a,b=urlsplit(value),urlsplit(wanted)
        return a.scheme==b.scheme and a.netloc==b.netloc and a.path.rstrip("/")==b.path.rstrip("/") and not a.query and not a.fragment
    except (ValueError,TypeError):return False
def classify(text,hrefs):
    return {"wechat":bool(WECHAT.search(text)),"wechat_id_only":bool(re.search(r"\bAIPMAndy\b",text)),"personal":any(exact(x,BRAND_LINKS["personal"]) for x in hrefs),"company":any(exact(x,BRAND_LINKS["company"]) for x in hrefs),"service":any(exact(x,BRAND_LINKS["service"]) for x in hrefs)}
def inventory():
    repos=public_inventory()
    repos={k:v for k,v in repos.items() if not v.get("fork")}
    issues=[]
    plan=(ROOT/"docs/site-upgrade/PLAN.md").read_text(encoding="utf-8")
    try: sitemap=sitemap_paths(public_fetch("https://aipmandy.github.io/sitemap.xml")["body"])
    except Exception as e:sitemap=set();issues.append("root sitemap: "+str(e))
    entries={}
    def add(url,source):
        u=route(url)
        if u:entries.setdefault(u,set()).add(source)
    for row in targets(repos,plan,sitemap):add(row["url"],"public inventory / plan / sitemap")
    try:
        # Public GitHub catalog; no private repository records.
        data=api_json("repos/AIPMAndy/FreeKit/contents/projects.json")
        projects=json.loads(base64.b64decode(data["content"]))
        for item in projects:
            if item.get("website_status")=="verified" or item.get("online_status")=="content_verified":
                add(item.get("online_url"),"FreeKit historically checked entry")
    except Exception as e:issues.append("FreeKit catalog: "+str(e))
    try:
        # Exact current public root tree; include portal-owned first-level pages.
        branch=api_json("repos/AIPMAndy/AIPMAndy.github.io/branches/main")
        sha=branch["commit"]["sha"]
        tree=api_json("repos/AIPMAndy/AIPMAndy.github.io/git/trees/"+quote(sha,safe="")+"?recursive=1")
        if tree.get("truncated"):issues.append("portal tree truncated")
        for item in tree.get("tree",[]):
            path=item.get("path","")
            if item.get("type")=="blob" and re.fullmatch(r"[A-Za-z0-9._-]+/index\.html",path):
                add("https://aipmandy.github.io/"+path[:-10],"portal source tree")
    except Exception as e:issues.append("portal tree: "+str(e))
    return repos,entries,issues

DOM="""() => {
    const visible = e => {
      if (!e.getClientRects().length) return false;
      for(let n=e;n && n.nodeType===1;n=n.parentElement) {
        const s=getComputedStyle(n);
        if(n.hidden || s.display==='none' || s.visibility==='hidden' || s.visibility==='collapse' || Number(s.opacity)===0) return false;
      }
      return true;
    };
    const links=[...document.querySelectorAll('a[href]')].filter(e=>visible(e)&&e.innerText.trim()&&getComputedStyle(e).pointerEvents!=='none').map(e=>e.href);
    const text=document.body?document.body.innerText:'';
    const copy=[...document.querySelectorAll('button,[role=button]')].filter(e=>visible(e)&&!e.disabled&&/(?:复制.*微信|copy.*wechat|wechat.*copy)/i.test((e.innerText||'')+' '+(e.getAttribute('aria-label')||''))).length>0;
    return {text,links,copy,overflow:Math.max(0,document.documentElement.scrollWidth-innerWidth)};
}"""
async def run_browser(entries):
    from playwright.async_api import async_playwright
    limit=asyncio.Semaphore(5)
    async with async_playwright() as p:
        browser=await p.chromium.launch()
        async def check(url,sources):
            async with limit:
                row={"url":url,"sources":sorted(sources),"views":[]}
                for width in (360,1280):
                    view={"width":width,"status":"UNVERIFIED"}
                    ctx=None
                    try:
                        ctx=await browser.new_context(viewport={"width":width,"height":900},service_workers="block",reduced_motion="reduce")
                        async def handle(r):
                            # Read-only, exact public origin. Never submit forms or follow foreign URLs.
                            if r.request.method in ("GET","HEAD") and (own_url(r.request.url) or r.request.url.startswith(("data:","blob:"))):await r.continue_()
                            else:await r.abort()
                        await ctx.route("**/*",handle)
                        page=await ctx.new_page()
                        resp=await page.goto(url,wait_until="domcontentloaded",timeout=15000)
                        view["http"]=resp.status if resp else None
                        view["final_url"]=page.url
                        if resp and resp.status==200 and own_url(page.url):
                            await page.wait_for_timeout(300)
                            data=await page.evaluate(DOM)
                            view.update(classify(data["text"],data["links"]),copy_control=data["copy"],overflow_px=data["overflow"])
                            view["status"]="PRESENT" if all(view[k] for k in ("wechat","personal","company")) else "NEEDS_REVIEW"
                    except Exception as e:view["error"]=str(e)[:250]
                    finally:
                        if ctx:await ctx.close()
                    row["views"].append(view)
                if any(x["status"]=="UNVERIFIED" for x in row["views"]):row["status"]="UNVERIFIED"
                elif all(x["status"]=="PRESENT" for x in row["views"]):row["status"]="PRESENT"
                else:row["status"]="NEEDS_REVIEW"
                print(row["status"],url,json.dumps(row["views"],ensure_ascii=False),flush=True)
                return row
        rows=await asyncio.gather(*(check(u,s) for u,s in sorted(entries.items())))
        await browser.close()
        return rows

def main():
    out=ROOT/"portfolio-brand-artifacts";out.mkdir(exist_ok=True)
    repos,entries,issues=inventory()
    rows=asyncio.run(run_browser(entries))
    report={"utc":datetime.now(timezone.utc).isoformat(),"public_repo_candidates":len(repos),"entry_count":len(rows),"inventory_errors":issues,"present":sum(x["status"]=="PRESENT" for x in rows),"needs_review":sum(x["status"]=="NEEDS_REVIEW" for x in rows),"unverified":sum(x["status"]=="UNVERIFIED" for x in rows),"limitations":["Two rendered viewport samples per known public Pages entry, not every subpage or custom domain.","Same-origin read-only GET/HEAD; third-party resources blocked. Contact drawer may need separate manual review.","Copy control presence only; no claim of clipboard success or external link health. Dedicated per-site release tests required.","PRESENT means three visible entries detected, not Stage 6 or actual conversion."],"rows":rows}
    (out/"brand-audit.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with (out/"brand-audit.csv").open("w",encoding="utf-8-sig",newline="") as f:
        fields=["url","status","width","http","wechat","personal","company","service","copy_control","overflow_px","error"]
        w=csv.DictWriter(f,fields,extrasaction="ignore");w.writeheader()
        for row in rows:
            for v in row["views"]:w.writerow({**v,"url":row["url"]})
    print("BRAND_SUMMARY "+json.dumps({k:v for k,v in report.items() if k!="rows"},ensure_ascii=False),flush=True)
if __name__=="__main__":main()
