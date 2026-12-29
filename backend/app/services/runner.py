
import asyncio

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError, sync_playwright

from backend.app.services.compiler import validate_url


def _resolve_click_locator(page, role: str, name: str):
    locator = page.get_by_role(role, name=name, exact=True)
    try:
        locator.first.wait_for(state="visible", timeout=10000)
    except PlaywrightTimeoutError:
        pass

    count = locator.count()
    if count == 1:
        return locator

    if count == 0:
        fallback = page.get_by_role(role, name=name, exact=False)
        try:
            fallback.first.wait_for(state="visible", timeout=3000)
        except PlaywrightTimeoutError:
            pass

        fallback_count = fallback.count()
        if fallback_count == 1:
            return fallback
        if fallback_count > 1:
            raise ValueError(
                f"Expected one {role} named '{name}', found 0 exact and {fallback_count} partial matches."
            )

    raise ValueError(f"Expected one {role} named '{name}', found {count}.")


def _run_workflow_sync(definition: dict, headless: bool = True) -> dict:
    workflow = definition.get("workflow", {})
    steps = workflow.get("steps", [])

    if not steps or len(steps) > 100:
        raise ValueError("Workflow must contain between 1 and 100 steps.")

    completed = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page()

        try:
            for step in steps:
                kind = step.get("type")

                if kind == "navigate":
                    url = validate_url(step["url"])

                    page.goto(
                        url,
                        wait_until="domcontentloaded",
                        timeout=30000
                    )

                elif kind == "click":
                    target = step["target"]
                    role = target.get("role")
                    name = target.get("name")

                    if role not in {"button", "link"} or not name:
                        raise ValueError(
                            "Only named button/link targets are supported."
                        )

                    locator = _resolve_click_locator(page, role, name)
                    locator.click(timeout=10000)
                    try:
                        page.wait_for_load_state("domcontentloaded", timeout=10000)
                    except PlaywrightTimeoutError:
                        pass

                else:
                    raise ValueError(
                        f"Unsupported action type: {kind}"
                    )

                completed.append({
                    "step_id": step.get("id"),
                    "status": "completed"
                })

            return {
                "completed_steps": completed,
                "final_url": page.url,
                "page_title": page.title()
            }

        finally:
            browser.close()


async def run_workflow(definition: dict, headless: bool = True) -> dict:
    # Playwright runs in its own worker thread.
    # This avoids Windows asyncio subprocess compatibility problems.
    return await asyncio.to_thread(
        _run_workflow_sync,
        definition,
        headless
    )
