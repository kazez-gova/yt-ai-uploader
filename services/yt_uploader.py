import os
import time
from playwright.sync_api import sync_playwright

PROFILE_DIR = os.path.abspath("browser_profile")

def login_youtube_session():
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=PROFILE_DIR,
            headless=False,
            args=["--disable-blink-features=AutomationControlled"]
        )
        page = context.new_page()
        page.goto("https://studio.youtube.com")
        page.wait_for_event("close", timeout=0)
        context.close()

def upload_video_to_youtube(
    video_path: str,
    title: str,
    description: str,
    visibility: str = "PRIVATE",
    thumbnail_path: str = None
) -> str:
    abs_video_path = os.path.abspath(video_path)
    if not os.path.exists(abs_video_path):
        raise FileNotFoundError(f"File video tidak ditemukan: {abs_video_path}")

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=PROFILE_DIR,
            headless=False,
            args=["--disable-blink-features=AutomationControlled"]
        )
        page = context.new_page()
        page.goto("https://studio.youtube.com", timeout=60000)

        page.wait_for_selector("#create-icon", timeout=60000)
        page.click("#create-icon")
        page.click("#text-item-0")

        page.locator("input[type='file']").first.set_input_files(abs_video_path)

        title_box = page.locator("#textbox").nth(0)
        title_box.wait_for(state="visible", timeout=60000)
        title_box.fill("")
        title_box.fill(title[:100])

        desc_box = page.locator("#textbox").nth(1)
        desc_box.fill("")
        desc_box.fill(description[:5000])

        # Upload thumbnail jika tersedia (khusus video reguler / non-Shorts)
        if thumbnail_path and os.path.exists(thumbnail_path):
            thumb_input = page.locator("input#file-loader[type='file']")
            if thumb_input.count() > 0:
                thumb_input.set_input_files(os.path.abspath(thumbnail_path))
                time.sleep(2)

        page.locator("tp-yt-paper-radio-button[name='VIDEO_MADE_FOR_KIDS_NOT_MFK']").click()

        for _ in range(3):
            page.locator("#next-button").click()
            time.sleep(1)

        target_vis = visibility.upper() if visibility.upper() in ["PRIVATE", "UNLISTED", "PUBLIC"] else "PRIVATE"
        page.locator(f"tp-yt-paper-radio-button[name='{target_vis}']").click()
        time.sleep(1)

        page.locator("#done-button").click()
        time.sleep(5)

        context.close()
        return f"Video '{title}' berhasil diunggah dengan status {target_vis}!"
