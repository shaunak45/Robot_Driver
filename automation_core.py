import json
import asyncio
import google.generativeai as genai
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError
import sys

if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

# genai.configure(api_key="AIzaSyCODQ18LiMDwk4Ugb9xADtgd-382qTA1hE")
genai.configure(api_key="AIzaSyAjUlnBNR6og84-rjLMF4d8b2udEyFw6k0")

model = genai.GenerativeModel("gemini-2.5-flash")


async def extract_page_context(page, limit=50):
    elements = await page.query_selector_all("a, button, input, span, div")
    context = []
    for el in elements[:limit]:
        try:
            role = await el.get_attribute("role")
            text = (await el.text_content() or "").strip().replace("\n", " ")
            href = await el.get_attribute("href")
            tag = await el.evaluate("el => el.tagName.toLowerCase()", el)
            if text:
                context.append({
                    "role": role,
                    "text": text[:80],
                    "href": href,
                    "tag": tag
                })
        except Exception:
            continue
    return context


async def get_llm_plan(goal, page_context, current_url):
    prompt = f"""
        You are a web automation AI agent using Playwright.
        The current page URL is: {current_url}
        The user's goal: "{goal}"
        Here’s a simplified snapshot of the page: {json.dumps(page_context, indent=2)}
        Generate a structured JSON plan using actions ["click", "type", "press", "navigate", "wait", "extract"].
        Return ONLY valid JSON, no Markdown, no commentary.
        Example output:
        [
        {{"action": "type", "selector": "input[name='q']", "value": "wireless mouse"}},
        {{"action": "press", "selector": "input[name='q']", "key": "Enter"}},
        {{"action": "wait", "selector": "div.results"}}
        ]
        """
    try:
        response = model.generate_content(prompt)
        text = (response.text or "").strip()

        if not text or text.startswith("Internal") or text.startswith("<"):
            print("❌ Gemini returned invalid JSON:", text)
            return []

        clean = text.replace("```json", "").replace("```", "").strip()
        plan = json.loads(clean)
        return plan if isinstance(plan, list) else [plan]

    except json.JSONDecodeError as e:
        print("❌ JSON parse failed:", e, "\nRaw output:", text)
        return []
    except Exception as e:
        print("❌ Plan generation failed:", e)
        return []


async def execute_plan(page, plan, flag):
    extracted_data = []
    print(plan)
    for step in plan:
        try:
            action = step.get("action")
            selector = step.get("selector")
            value = step.get("value")

            if action == "navigate":
                await page.goto(step.get("url"), timeout=60000)
            elif action == "click":
                await page.click(selector, timeout=5000)
            elif action == "type":
                await page.fill(selector, value)
            elif action == "press":
                await page.press(selector, step.get("key", "Enter"))
            elif action == "wait":
                await page.wait_for_selector(selector, timeout=15000)
            elif action == "extract":
                elements = await page.query_selector_all(selector)
                for el in elements:
                    prop = step.get("property", "textContent")
                    text = await el.evaluate(f"el => el.{prop}")
                    # text = text.strip() if text else ""
                    if(text):
                        print("Extracted:", text)
                        extracted_data.append(text)
                        flag = True
                        break
        except Exception as e:
            print("Step failed:", step, e)
        if(flag):
            break
    
    return extracted_data, flag



async def run_automation(url, goal):
    extracted_all = []
    flag = False
    try:
        async with async_playwright() as p:
            print("Launching browser...")
            browser = await p.chromium.launch(headless=False)
            page = await browser.new_page()

            print(f"Navigating to {url} ...")
            await page.goto(url, timeout=60000)

            try:
                await page.click("text=Accept", timeout=3000)
                print("Accepted cookie popup.")
            except PlaywrightTimeoutError:
                pass

            while True:
                if(flag):
                    break
                context = await extract_page_context(page)
                plan = await get_llm_plan(goal, context, page.url)

                if not plan:
                    print("Task complete or no plan returned.")
                    break

                extracted, flag = await execute_plan(page, plan, flag)
                extracted_all.extend(extracted)

            await browser.close()
            print("Task completed successfully!")
            print({"status": "success", "extracted": extracted_all})
        return {"status": "success", "extracted": extracted_all}

    except PlaywrightTimeoutError:
        return {"status": "error", "message": "Page load timed out"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


async def run_automation_wrapper(url, goal):
    """Wrapper for FastAPI to run safely."""
    return await asyncio.to_thread(lambda: asyncio.run(run_automation(url, goal)))
