"""Run desktop and mobile workflows, record full-page visual artifacts."""
import argparse,os,subprocess,sys,time
from pathlib import Path
from urllib.request import urlopen
from playwright.sync_api import sync_playwright,expect

def main():
    p=argparse.ArgumentParser();p.add_argument("--url");p.add_argument("--screenshots",default="test-results");a=p.parse_args()
    out=Path(a.screenshots);out.mkdir(parents=True,exist_ok=True);base=a.url or "http://127.0.0.1:8589";proc=None
    if not a.url:proc=subprocess.Popen([sys.executable,"-m","uvicorn","harbordesk.server:app","--host","127.0.0.1","--port","8589"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:
                if urlopen(base+"/api/health",timeout=3).status==200:break
            except Exception:time.sleep(.25)
        else:raise RuntimeError("Server not ready")
        with sync_playwright() as pw:
            opts={"headless":True,"args":["--no-sandbox"]}
            if os.environ.get("CHROMIUM_PATH"):opts["executable_path"]=os.environ["CHROMIUM_PATH"]
            browser=pw.chromium.launch(**opts)
            for label,w,h in [("desktop",1440,1000),("mobile",390,844)]:
                ctx=browser.new_context(viewport={"width":w,"height":h},device_scale_factor=1,accept_downloads=True)
                page=ctx.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                def show(route,heading):
                    page.goto(base+"/#"+route);expect(page.get_by_role("heading",name=heading,exact=True)).to_be_visible(timeout=15000); page.evaluate("window.scrollTo(0,0)")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),route+" page overflows"
                    expect(page.get_by_role("heading",name=heading,exact=True)).to_be_in_viewport()
                    page.screenshot(path=str(out/f"{label}-{route}.png"),full_page=True)
                show("chat","Support assistant")
                expect(page.locator("#record-count")).to_have_text("40")
                def ask(q,kind,expected):
                    page.locator("#message").fill(q);page.locator("#send").click()
                    expect(page.locator("#send")).to_be_enabled(timeout=10000)
                    expect(page.locator("#evidence-status")).to_have_text(kind);expect(page.locator("#chat-log")).to_contain_text(expected)
                ask("How long until my refund arrives?","Grounded","5 business days");expect(page.locator("#evidence")).to_contain_text("HD-20")
                ask("What should I do next?","Context","Check the return status")
                ask("refund","Clarify","more than one possible policy")
                ask("What is the capital of France?","Handoff","couldn't find a reliable answer")
                ask("My password is secret","Privacy","remove sensitive details");expect(page.locator("#chat-log")).not_to_contain_text("My password is secret")
                ask("track my order","Grounded","shipping confirmation")
                page.evaluate("window.scrollTo(0,0)");page.screenshot(path=str(out/f"{label}-conversation.png"),full_page=True)
                with page.expect_download() as d:page.locator("#export-chat").click()
                assert d.value.suggested_filename=="harbordesk-conversation.json"
                page.locator("#new-chat").click();expect(page.locator("#chat-log .message")).to_have_count(1)
                show("knowledge","Knowledge base")
                page.locator("#kb-category").select_option("Returns");expect(page.locator("#kb-count")).to_have_text("8 of 40 policies")
                page.locator("#kb-search").fill("nonexistent");expect(page.locator("#kb-list")).to_contain_text("No matching policies")
                page.evaluate("window.scrollTo(0,0)");page.screenshot(path=str(out/f"{label}-empty.png"),full_page=True)
                page.locator("#kb-search").fill("Refund timeline");expect(page.locator("#kb-count")).to_have_text("1 of 40 policies")
                page.get_by_role("button",name="Ask assistant →").click();expect(page.locator("#evidence-status")).to_have_text("Grounded")
                show("benchmark","Quality analytics")
                expect(page.locator("#bench-metrics")).to_contain_text("48")
                assert page.evaluate("Array.from(document.querySelectorAll('.table-wrap')).filter(e=>e.getBoundingClientRect().width>0).every(e=>e.scrollWidth<=e.clientWidth+1)")
                page.locator("#bench-filter").select_option("Fail");expect(page.locator("#bench-table")).to_contain_text("No cases match this filter.")
                with page.expect_download() as d:page.locator("#download-bench").click()
                assert d.value.suggested_filename=="harbordesk-benchmark.json"
                show("tickets","Ticket drafts");page.locator("#ticket-new").click();page.locator("#ticket-subject").fill("Delivery investigation");page.locator("#ticket-description").fill("Parcel is late. No customer details provided.");page.locator("#ticket-category").select_option("Delivery");page.get_by_role("button",name="Save local draft").click();expect(page.locator("#ticket-list")).to_contain_text("Delivery investigation")
                page.evaluate("window.scrollTo(0,0)");page.screenshot(path=str(out/f"{label}-draft.png"),full_page=True)
                with page.expect_download() as d:page.get_by_role("button",name="Export JSON ↓",exact=True).click()
                assert d.value.suggested_filename.startswith("harbordesk-HD-D-")
                page.get_by_role("button",name="Delete draft").click();expect(page.locator("#ticket-list")).to_contain_text("No ticket drafts yet")
                show("method","Evaluation methodology")
                if label=="mobile":
                    page.locator("#menu").click();expect(page.locator("#sidebar")).to_be_visible();page.get_by_role("link",name="Support assistant").click();expect(page.locator("#sidebar")).not_to_be_visible()
                if errors:raise AssertionError(errors)
                ctx.close();print(label,"passed")
            browser.close()
    finally:
        if proc:proc.terminate();proc.wait(timeout=10)
if __name__=="__main__":main()
