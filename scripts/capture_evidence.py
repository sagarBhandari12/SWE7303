"""Captures genuine screenshots of the running system with a real browser.

    python scripts/capture_evidence.py [--jenkins-build N] [--only jenkins|app]

Requires: playwright (uses the locally installed Google Chrome), the Compose
stack on http://localhost:8080 and the lab Jenkins on http://localhost:8090.
Every image is a real capture of the live tool; nothing is drawn or edited.
Test accounts use generated throw-away passwords and @example.ac.uk e-mails.
"""
import argparse
import secrets
from datetime import datetime, timedelta
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parents[1] / "docs" / "evidence" / "screenshots"
import os

APP = os.getenv("APP_URL", "http://localhost:8080")
JENKINS = "http://localhost:8090"


def shot(page, name, full=False):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{os.getenv('SHOT_PREFIX', '')}{name}.png"   # e.g. SHOT_PREFIX=AWS- for the ALB run
    page.screenshot(path=str(path), full_page=full)
    print("saved", path.name)


def jenkins(browser, build):
    page = browser.new_page(viewport={"width": 1500, "height": 900})
    job = f"{JENKINS}/job/campus-appointments/job/main"
    page.goto(f"{JENKINS}/"); page.wait_for_load_state("networkidle")
    shot(page, "EV-J01-jenkins-dashboard")
    page.goto(f"{JENKINS}/job/campus-appointments/"); page.wait_for_load_state("networkidle")
    shot(page, "EV-J02-jenkins-multibranch-job")
    page.goto(f"{job}/"); page.wait_for_load_state("networkidle"); page.wait_for_timeout(2500)
    shot(page, "EV-J03-jenkins-stage-view-main", full=True)
    page.goto(f"{job}/{build}/pipeline-overview/"); page.wait_for_load_state("networkidle"); page.wait_for_timeout(3000)
    shot(page, f"EV-J04-jenkins-build-{build}-pipeline-graph", full=True)
    page.goto(f"{job}/{build}/testReport/"); page.wait_for_load_state("networkidle")
    shot(page, f"EV-J05-jenkins-build-{build}-test-results", full=True)
    page.goto(f"{job}/{build}/console"); page.wait_for_load_state("networkidle")
    page.keyboard.press("End"); page.wait_for_timeout(800)
    shot(page, f"EV-J06-jenkins-build-{build}-console-end")
    page.goto(f"{job}/1/console"); page.wait_for_load_state("networkidle")
    page.get_by_text("I001").first.scroll_into_view_if_needed(); page.wait_for_timeout(500)
    shot(page, "EV-J07-jenkins-build-1-failed-lint")
    page.close()


def app(browser):
    tag = secrets.token_hex(3)
    pw_staff, pw_student = secrets.token_urlsafe(12) + "9!", secrets.token_urlsafe(12) + "9!"
    staff_email, student_email = f"adviser-{tag}@example.ac.uk", f"student-{tag}@example.ac.uk"

    def register(page, email, pw, name, role):
        page.goto(APP); page.wait_for_load_state("networkidle")
        page.fill("input[name=email]", email); page.fill("input[name=password]", pw)
        page.fill("input[name=full_name]", name); page.select_option("select[name=role]", role)
        page.click("button[data-action=register]"); page.wait_for_timeout(1200)

    def sign_in(page, email, pw):
        page.goto(APP); page.wait_for_load_state("networkidle")
        page.fill("input[name=email]", email); page.fill("input[name=password]", pw)
        page.click("button[data-action=login]"); page.wait_for_timeout(1200)

    # --- 1. staff publishes three slots (Create)
    ctx = browser.new_context(viewport={"width": 1200, "height": 900})
    page = ctx.new_page()
    page.goto(APP); page.wait_for_load_state("networkidle")
    shot(page, "EV-A01-app-sign-in-page")
    register(page, staff_email, pw_staff, "Demo Adviser", "staff")
    start = (datetime.now() + timedelta(days=2)).replace(hour=10, minute=0, second=0, microsecond=0)
    # Unique suffix per run so earlier runs' slots in the same database never match.
    locs = {k: f"{v} [{tag}]" for k, v in
            {"ss": "Student Services, Room 2.14", "ch": "Careers Hub, Desk 3", "wb": "Wellbeing Centre, Room 1"}.items()}
    for i, loc in enumerate(locs.values()):
        s = start + timedelta(hours=i)
        page.fill("input[name=start_time]", s.strftime("%Y-%m-%dT%H:%M"))
        page.fill("input[name=end_time]", (s + timedelta(minutes=30)).strftime("%Y-%m-%dT%H:%M"))
        page.fill("input[name=location]", loc)
        page.click("#slot-form button"); page.wait_for_timeout(900)
    shot(page, "EV-A02-staff-created-slots", full=True)
    ctx.close()

    # --- 2. student books (Create), reschedules (Update), cancels (Delete)
    ctx = browser.new_context(viewport={"width": 1200, "height": 900})
    page = ctx.new_page()
    register(page, student_email, pw_student, "Demo Student", "student")
    shot(page, "EV-A03-student-sees-available-slots", full=True)
    page.locator("#slot-list li", has_text=locs["ch"]).get_by_role("button", name="Book").click()
    page.wait_for_timeout(1200)
    shot(page, "EV-A04-student-booked-with-notification", full=True)
    first = page.locator("#booking-list li").first
    first.locator("select").select_option(label=first.locator("select option", has_text=locs["ss"]).inner_text())
    page.wait_for_timeout(1200)
    shot(page, "EV-A05-student-rescheduled-booking", full=True)
    page.locator("#slot-list li", has_text=locs["wb"]).get_by_role("button", name="Book").click()
    page.wait_for_timeout(1000)
    page.locator("#booking-list li", has_text=locs["wb"]).get_by_role("button", name="Cancel").click()
    page.wait_for_timeout(1200)
    shot(page, "EV-A06-student-cancelled-booking", full=True)
    ctx.close()

    # --- 3. staff records the outcome (status management)
    ctx = browser.new_context(viewport={"width": 1200, "height": 900})
    page = ctx.new_page()
    sign_in(page, staff_email, pw_staff)
    page.locator("#booking-list li", has_text=locs["ss"]).get_by_role("button", name="Completed").click()
    page.wait_for_timeout(1200)
    shot(page, "EV-A07-staff-marked-appointment-completed", full=True)
    ctx.close()

    # --- health endpoints through the gateway
    page = browser.new_page(viewport={"width": 900, "height": 250})
    for svc in ("users", "bookings", "notifications"):
        page.goto(f"{APP}/api/{svc}/health")
        shot(page, f"EV-A08-health-{svc}")
    page.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--jenkins-build", type=int, default=2)
    ap.add_argument("--only", choices=["jenkins", "app"])
    args = ap.parse_args()
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        if args.only in (None, "jenkins"):
            jenkins(b, args.jenkins_build)
        if args.only in (None, "app"):
            app(b)
        b.close()
