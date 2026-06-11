import csv
import threading
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

from django.db import models, connection
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone

from aiis_core.models import Institution, FacultyContact, Department, ScrapeJob
from aiis_core.forms import InstitutionForm, CSVUploadForm

# ─────────────────────────────────────────────────────────────
# ROLE HELPERS
# ─────────────────────────────────────────────────────────────


def is_main_admin(user):
    """Full access: Django superusers OR users with main_admin role."""
    if user.is_superuser:
        return True
    return hasattr(user, "userprofile") and user.userprofile.role == "main_admin"


def is_any_role(user):
    """Read-only access: any logged-in user with a UserProfile."""
    return user.is_superuser or hasattr(user, "userprofile")


# ─────────────────────────────────────────────────────────────
# DASHBOARD / INSTITUTION LIST
# ─────────────────────────────────────────────────────────────


@login_required(login_url="/login/")
@user_passes_test(is_any_role, login_url="/login/")
def institution_list(request):
    scraped_institutions = Institution.objects.filter(score__isnull=False).order_by("-last_updated")
    total_count = scraped_institutions.count()
    eng_count = scraped_institutions.filter(category="Engineering").count()
    arts_count = scraped_institutions.filter(category="Arts_and_Science").count()
    priority_count = scraped_institutions.filter(priority="High").count()

    total_faculty = FacultyContact.objects.filter(institution__score__isnull=False).count()
    dept_count = Department.objects.filter(institution__score__isnull=False).count()
    avg_depts = round(dept_count / total_count, 1) if total_count > 0 else 0

    now = timezone.now()
    added_month = Institution.objects.filter(last_updated__month=now.month, last_updated__year=now.year).count()

    from django.db.models import Count
    top_district = scraped_institutions.exclude(district__isnull=True).exclude(district__exact='').values('district').annotate(dcount=Count('district')).order_by('-dcount').first()
    district_target = top_district['district'] if top_district else "None"

    return render(
        request,
        "aiis_core/institution_list.html",
        {
            "institutions": scraped_institutions,
            "is_main_admin": is_main_admin(request.user),
            "stats": {
                "total": total_count,
                "eng": eng_count,
                "arts": arts_count,
                "priority": priority_count,
                "total_faculty": total_faculty,
                "avg_depts": avg_depts,
                "added_month": added_month,
                "district_target": district_target,
            },
        },
    )


# ─────────────────────────────────────────────────────────────
# ADD INSTITUTION
# ─────────────────────────────────────────────────────────────


@login_required(login_url="/login/")
@user_passes_test(is_main_admin, login_url="/login/")
def add_institution(request):
    if request.method == "POST":
        form_type = request.POST.get("form_type")

        if form_type == "manual":
            # Read raw POST fields (template uses raw inputs, not Django form widgets)
            college_name = request.POST.get("college_name", "").strip()
            college_url = request.POST.get("college_url", "").strip()

            if not college_name or not college_url:
                messages.error(request, "Both College Name and URL are required.")
            elif not (
                college_url.startswith("http://") or college_url.startswith("https://")
            ):
                messages.error(request, "URL must start with http:// or https://")
            elif Institution.objects.filter(college_url=college_url).exists():
                messages.warning(
                    request, f"Institution with this URL already exists. Skipped."
                )
                return redirect("add_institution")
            else:
                Institution.objects.create(
                    college_name=college_name, college_url=college_url
                )
                messages.success(
                    request,
                    f'"{college_name}" added successfully!',
                )
                return redirect("add_institution")

        elif form_type == "csv":
            csv_form = CSVUploadForm(request.POST, request.FILES)
            if csv_form.is_valid():
                csv_file = request.FILES["csv_file"]
                try:
                    decoded_file = csv_file.read().decode("utf-8").splitlines()
                    reader = csv.DictReader(decoded_file)
                    added_count = 0
                    skipped_count = 0
                    invalid_count = 0
                    for row in reader:
                        college_name = row.get("college_name", "").strip()
                        college_url = row.get("college_url", "").strip()
                        if not college_name or not college_url:
                            invalid_count += 1
                            continue
                        if not (
                            college_url.startswith("http://")
                            or college_url.startswith("https://")
                        ):
                            invalid_count += 1
                            continue
                        if college_name and college_url:
                            if not Institution.objects.filter(
                                college_url=college_url
                            ).exists():
                                Institution.objects.create(
                                    college_name=college_name, college_url=college_url
                                )
                                added_count += 1
                            else:
                                skipped_count += 1
                    msg = f"CSV processed: {added_count} added, {skipped_count} skipped (duplicates)."
                    if invalid_count:
                        msg += f" {invalid_count} row(s) skipped (missing/invalid URL)."
                    messages.success(request, msg)
                    return redirect("add_institution")
                except Exception as e:
                    messages.error(request, f"CSV Error: {str(e)}")

    # FIX 5: Show ALL institutions not yet scraped on this page
    institutions = Institution.objects.all().order_by("-institution_id")
    return render(
        request,
        "aiis_core/add_institution.html",
        {
            "manual_form": InstitutionForm(),
            "csv_form": CSVUploadForm(),
            "institutions": institutions,
        },
    )



# ─────────────────────────────────────────────────────────────
# MODULE 3+4: SCRAPER ORCHESTRATOR
# ─────────────────────────────────────────────────────────────

import time as _time

# Rich in-memory job state (fast real-time polling; DB used for history)
_scrape_job = {
    "running":     False,
    "started_at":  None,
    "finished_at": None,
    "last_result": "Not run yet",
    "colleges": [
        {"id": None, "name": "PSG College of Technology",          "url": "psgtech.edu",   "status": "pending", "logs": [], "faculty_found": 0, "depts_found": 0, "placement": False, "score": None},
        {"id": None, "name": "Kongu Engineering College",           "url": "kongu.ac.in",  "status": "pending", "logs": [], "faculty_found": 0, "depts_found": 0, "placement": False, "score": None},
        {"id": None, "name": "PSG College of Arts and Science",     "url": "psgcas.ac.in", "status": "pending", "logs": [], "faculty_found": 0, "depts_found": 0, "placement": False, "score": None},
        {"id": None, "name": "Govt Arts College (Autonomous), CBE", "url": "gacbe.ac.in",  "status": "pending", "logs": [], "faculty_found": 0, "depts_found": 0, "placement": False, "score": None},
    ],
}


def _log(college_key, msg, level="info"):
    """Append a timestamped log to the matching college slot."""
    ts = datetime.now().strftime("%H:%M:%S")
    entry = {"ts": ts, "msg": msg, "level": level}
    for c in _scrape_job["colleges"]:
        if college_key and (
            str(college_key) == str(c.get("id")) or
            (isinstance(college_key, str) and college_key.lower() in c["name"].lower())
        ):
            c["logs"].append(entry)
            return
    if _scrape_job["colleges"]:
        _scrape_job["colleges"][-1]["logs"].append(entry)


def _run_scrape_with_tracking(single_inst_id=None, user_id=None):
    """Background worker: scrapes one or all pending institutions, persists to ScrapeJob."""
    global _scrape_job
    from aiis_core import scraper_advanced
    from aiis_core.intelligence_engine import run_intelligence_engine
    from aiis_core.models import Institution, Department, FacultyContact, PlacementOfficer, ScrapeJob
    from django.db import transaction
    from django.utils import timezone

    _scrape_job["running"]     = True
    _scrape_job["started_at"]  = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    _scrape_job["finished_at"] = None

    targets = (Institution.objects.filter(institution_id=single_inst_id)
               if single_inst_id
               else Institution.objects.filter(score__isnull=True))
    errors = 0

    for inst in targets:
        cid   = inst.institution_id
        cname = inst.college_name
        curl  = inst.college_url

        # Create DB job record
        db_job = ScrapeJob.objects.create(
            institution=inst,
            college_name=cname,
            college_url=curl,
            status='running',
            started_at=timezone.now(),
            created_by_id=user_id,
        )

        # Update in-memory slot
        slot = next((c for c in _scrape_job["colleges"] if c.get("id") == cid), None)
        if not slot:
            slot = next((c for c in _scrape_job["colleges"] if c["url"] in curl or curl in c["url"]), None)
        if slot:
            slot["id"]     = cid
            slot["status"] = "running"
            slot["logs"]   = []

        _log(cid, f"🚀 Starting Harvester for {cname}")

        try:
            _log(cid, f"✅ Checking specialized configuration...")
            from urllib.parse import urlparse
            from aiis_core.scraper_manifest_4colleges import COLLEGE_MANIFESTS, scrape_from_manifest
            domain = urlparse(curl).netloc.replace("www.", "")

            if domain in COLLEGE_MANIFESTS:
                _log(cid, f"🚀 Executing Hardcoded System Manifest for {domain}")
                with transaction.atomic():
                    results = scrape_from_manifest(
                        inst, 
                        COLLEGE_MANIFESTS[domain], 
                        log_cb=lambda msg: _log(cid, msg)
                    )
                
                if slot: slot["depts_found"] = results["departments"]
                db_job.depts_found = results["departments"]
                _log(cid, f"👨‍🏫 Total faculty saved: {results['faculty']}")
                if slot: slot["faculty_found"] = results["faculty"]
                db_job.faculty_found = results["faculty"]
                if hasattr(inst, 'placement_officer') and slot: slot["placement"] = True

                # Intelligence Engine
                _log(cid, "🧠 Running Intelligence Engine...")
                
                # Fetch user preference for Hybrid Intelligence
                s_mode = 'rule_base'
                if user_id:
                    try:
                        from django.contrib.auth.models import User
                        u = User.objects.get(id=user_id)
                        s_mode = u.userprofile.scoring_mode
                    except: pass
                
                run_intelligence_engine(inst.institution_id, scoring_mode=s_mode)
                inst.refresh_from_db()

                if slot:
                    slot.update({"status": "done", "faculty_found": inst.faculty_contacts.count(),
                                 "depts_found": inst.departments.count(), "score": float(inst.score or 0),
                                 "priority": inst.priority, "maturity": inst.maturity,
                                 "breakdown": inst.score_breakdown})

                db_job.status     = 'completed'
                db_job.score_after = float(inst.score or 0)
                db_job.finished_at = timezone.now()
                db_job.save()
                _log(cid, f"✅ Score: {inst.score}/100 | {inst.priority} priority | {inst.maturity} maturity")
                continue

            config = scraper_advanced.get_special_config(curl)

            with transaction.atomic():
                session = scraper_advanced.ScrapeSession()
                _log(cid, f"🌐 Fetching main page: {curl}")
                base_soup = scraper_advanced.fetch_page_basics(curl)
                
                if not base_soup:
                    _log(cid, "❌ Failed to load main page", "error")
                    raise Exception("Failed to load main page")
                
                # Update basic meta
                inst.district = scraper_advanced.detect_district(base_soup.get_text())
                if config:
                    inst.category = config.get("category", "Engineering")
                inst.save(update_fields=["district", "category"])

                _log(cid, "🧹 Clearing old data...")
                inst.departments.all().delete()
                PlacementOfficer.objects.filter(institution=inst).delete()

                dept_map = {}
                total_faculty = 0

                if config:
                    # Specialized Handling
                    for d_url in config.get("dept_urls", []):
                        d_name = d_url.strip('/').split('/')[-1].replace("-", " ").title()
                        if not d_name: d_name = "Department"
                        dept_map[d_name] = Department.objects.create(institution=inst, department_name=d_name, department_type="Academic")
                    
                    _log(cid, f"🏛 {len(dept_map)} specialized departments created")
                    
                    for d_name, d_obj in dept_map.items():
                        _log(cid, f"🔍 Faculty for {d_name}...")
                        for f_url in config.get("faculty_urls", []):
                            f_soup = scraper_advanced.fetch_page_basics(f_url)
                            if f_soup:
                                staff = scraper_advanced.extract_staff_details(f_soup)
                                _log(cid, f"  ↳ Found: {len(staff)} profiles")
                                for s in staff:
                                    FacultyContact.objects.get_or_create(
                                        institution=inst, department=d_obj, email=s.get("email") or None,
                                        defaults={"faculty_name": s.get("name", "Staff"), "designation": s.get("designation"), "qualification": s.get("qualification"), "phone_number": s.get("phone", "N/A")}
                                    )
                                total_faculty += len(staff)
                    
                    po_urls = config.get("placement_urls", [])
                    if po_urls:
                        p_soup = scraper_advanced.fetch_page_basics(po_urls[0])
                        if p_soup:
                            po_data = scraper_advanced.extract_placement_details(p_soup)
                            if po_data:
                                PlacementOfficer.objects.update_or_create(
                                    institution=inst, defaults={"officer_name": po_data.get("name", "Placement Officer"), "email": po_data.get("email", ""), "phone_number": po_data.get("phone", "N/A")}
                                )
                                if slot: slot["placement"] = True
                
                else:
                    # General intelligent crawl
                    _log(cid, "🗺 Building navigation map...")
                    nav_map = scraper_advanced.build_nav_map(base_soup, curl)
                    depts = scraper_advanced.harvest_departments(nav_map, inst.category or "Engineering", session, curl)
                    
                    if not depts:
                        # Fallback department
                        dept_map["General"] = Department.objects.create(institution=inst, department_name="General Academic", department_type="Academic")
                    else:
                        for d in depts:
                            dept_map[d["name"]] = Department.objects.create(institution=inst, department_name=d["name"], department_type="Academic")
                    
                    _log(cid, f"🏛 {len(dept_map)} departments crawled")

                    # Extract staff from faculty nav links
                    all_fac_urls = nav_map.get("faculty", [])
                    for f_url in all_fac_urls[:3]:
                        _log(cid, f"🔍 Exploring faculty page...")
                        f_soup = scraper_advanced.fetch_page_basics(f_url)
                        if f_soup:
                            staff = scraper_advanced.extract_staff_details(f_soup)
                            _log(cid, f"  ↳ Extracted {len(staff)} staff members")
                            for s in staff:
                                d_obj = list(dept_map.values())[0] if dept_map else None
                                if d_obj:
                                    FacultyContact.objects.get_or_create(
                                        institution=inst, department=d_obj, email=s.get("email") or None,
                                        defaults={"faculty_name": s.get("name", "Staff"), "designation": s.get("designation"), "qualification": s.get("qualification"), "phone_number": s.get("phone", "N/A")}
                                    )
                            total_faculty += len(staff)
                            
                    # Placement
                    if nav_map.get("placement"):
                        p_soup = scraper_advanced.fetch_page_basics(nav_map["placement"][0])
                        if p_soup:
                            po_data = scraper_advanced.extract_placement_details(p_soup)
                            if po_data:
                                PlacementOfficer.objects.update_or_create(
                                    institution=inst, defaults={"officer_name": po_data.get("name", "Placement Officer"), "email": po_data.get("email", ""), "phone_number": po_data.get("phone", "N/A")}
                                )
                                if slot: slot["placement"] = True

                if slot: slot["depts_found"] = len(dept_map)
                db_job.depts_found = len(dept_map)
                _log(cid, f"👨‍🏫 Total faculty saved: {total_faculty}")
                if slot: slot["faculty_found"] = total_faculty
                db_job.faculty_found = total_faculty

                # Intelligence Engine
                _log(cid, "🧠 Running Intelligence Engine...")
                
                s_mode = 'rule_base'
                if user_id:
                    try:
                        from django.contrib.auth.models import User
                        u = User.objects.get(id=user_id)
                        s_mode = u.userprofile.scoring_mode
                    except: pass

                run_intelligence_engine(inst.institution_id, scoring_mode=s_mode)
                inst.refresh_from_db()

                if slot:
                    slot.update({"status": "done", "faculty_found": inst.faculty_contacts.count(),
                                 "depts_found": inst.departments.count(), "score": float(inst.score or 0),
                                 "priority": inst.priority, "maturity": inst.maturity,
                                 "breakdown": inst.score_breakdown})

                db_job.status     = 'completed'
                db_job.score_after = float(inst.score or 0)
                db_job.finished_at = timezone.now()
                db_job.save()
                _log(cid, f"✅ Score: {inst.score}/100 | {inst.priority} priority | {inst.maturity} maturity")

        except Exception as exc:
            import traceback
            errors += 1
            if slot: slot["status"] = "error"
            db_job.status        = 'failed'
            db_job.error_message = str(exc)
            db_job.finished_at   = timezone.now()
            db_job.save()
            _log(cid, f"❌ Error: {str(exc)}", "error")
            logger.error("Scrape failed for %s:\n%s", cname, traceback.format_exc())

    _scrape_job["running"]     = False
    _scrape_job["finished_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    _scrape_job["last_result"] = f"Finished. {errors} error(s)."


@login_required(login_url="/login/")
@user_passes_test(is_main_admin, login_url="/login/")
def trigger_targeted_scrape(request):
    """Triggers scrape for all pending (unscraped) colleges."""
    if request.method != "POST":
        return JsonResponse({"status": "error", "message": "POST required."})
    if _scrape_job["running"]:
        return JsonResponse({"status": "busy", "message": "Scrape already running."})
    cid = request.POST.get("institution_id")
    t = threading.Thread(target=_run_scrape_with_tracking, args=(cid, request.user.id), daemon=True)
    t.start()
    return JsonResponse({"status": "started", "message": "Scrape started in background."})


@login_required(login_url="/login/")
def scrape_status_api(request):
    """Returns full real-time scrape job state as JSON."""
    return JsonResponse(_scrape_job)


@login_required(login_url="/login/")
@user_passes_test(is_main_admin, login_url="/login/")
def scrape_jobs(request):
    """Consolidated Admin page: Add colleges and trigger/monitor scrapes."""
    if request.method == "POST":
        form_type = request.POST.get("form_type")
        if form_type == "manual":
            college_name = request.POST.get("college_name", "").strip()
            college_url  = request.POST.get("college_url", "").strip()
            if not college_name or not college_url:
                messages.error(request, "Both College Name and URL are required.")
            elif not (college_url.startswith("http://") or college_url.startswith("https://")):
                messages.error(request, "URL must start with http:// or https://")
            elif Institution.objects.filter(college_url=college_url).exists():
                messages.warning(request, "Institution with this URL already exists.")
            else:
                Institution.objects.create(college_name=college_name, college_url=college_url)
                messages.success(request, f'"{college_name}" added to scrape queue.')
            return redirect("scrape_jobs")

        elif form_type == "csv":
            csv_form = CSVUploadForm(request.POST, request.FILES)
            if csv_form.is_valid():
                csv_file = request.FILES["csv_file"]
                try:
                    decoded_file = csv_file.read().decode("utf-8").splitlines()
                    reader = csv.DictReader(decoded_file)
                    added = 0
                    for row in reader:
                        name = row.get("college_name", "").strip()
                        url  = row.get("college_url", "").strip()
                        if name and url and not Institution.objects.filter(college_url=url).exists():
                            Institution.objects.create(college_name=name, college_url=url)
                            added += 1
                    messages.success(request, f"CSV processed: {added} colleges added.")
                except Exception as e:
                    messages.error(request, f"CSV Error: {str(e)}")
            return redirect("scrape_jobs")

    all_insts = Institution.objects.all().order_by("-institution_id")
    scraped   = all_insts.filter(score__isnull=False)
    unscraped = all_insts.filter(score__isnull=True)

    # Sync in-memory slots if idle
    if not _scrape_job["running"]:
        _scrape_job["colleges"] = []
        for inst in all_insts:
            _scrape_job["colleges"].append({
                "id":           inst.institution_id,
                "name":         inst.college_name,
                "url":          inst.college_url,
                "status":       "done" if inst.score is not None else "pending",
                "logs":         [],
                "faculty_found": inst.faculty_contacts.count() if inst.score else 0,
                "depts_found":  inst.departments.count() if inst.score else 0,
                "placement":    hasattr(inst, 'placement_officer') if inst.score else False,
                "score":        float(inst.score) if inst.score else None,
                "priority":     inst.priority,
                "maturity":     inst.maturity,
                "breakdown":    inst.score_breakdown,
            })

    return render(request, "aiis_core/scrape_jobs.html", {
        "is_main_admin": is_main_admin(request.user),
        "job":           _scrape_job,
        "scraped":       scraped,
        "unscraped":     unscraped,
        "csv_form":      CSVUploadForm(),
    })


@login_required(login_url="/login/")
@user_passes_test(is_main_admin, login_url="/login/")
def scrape_history_api(request, inst_id):
    """Returns persistent ScrapeJob history and scraping method details for a college."""
    try:
        inst = Institution.objects.get(institution_id=inst_id)
        jobs = ScrapeJob.objects.filter(institution=inst).order_by('-created_at')[:5]
        
        history = []
        for j in jobs:
            history.append({
                "job_id": j.job_id,
                "input_type": j.input_type,
                "college_name": j.college_name or inst.college_name,
                "college_url": j.college_url or inst.college_url,
                "status": j.status,
                "started_at": j.started_at.strftime('%Y-%m-%d %H:%M:%S') if j.started_at else None,
                "finished_at": j.finished_at.strftime('%Y-%m-%d %H:%M:%S') if j.finished_at else None,
                "faculty_found": j.faculty_found,
                "depts_found": j.depts_found,
                "score_after": j.score_after,
                "error": j.error_message,
                "created_by": j.created_by.username if j.created_by else 'System'
            })
            
        from aiis_core import scraper_advanced
        from urllib.parse import urlparse
        from aiis_core.scraper_manifest_4colleges import COLLEGE_MANIFESTS
        domain = urlparse(inst.college_url).netloc.replace("www.", "")

        config = scraper_advanced.get_special_config(inst.college_url)
        if domain in COLLEGE_MANIFESTS:
            how_it_scrapes = {
                "method": "Hardcoded PDF/React Bypass Manifest",
                "rules": f"Uses hand-tuned logic to bypass SPA limitations and pull from static directories specifically built for {domain}."
            }
        elif config:
            how_it_scrapes = {
                "method": "Specialized Manifest",
                "rules": f"Uses exact URLs for {len(config.get('dept_urls', []))} departments. Targets designated faculty rosters dynamically."
            }
        else:
            how_it_scrapes = {
                "method": "Intelligent Heuristic Crawl",
                "rules": "Builds a navigation map from the homepage to automatically detect departments and extract staff logic using Regex DOM parsing and 'mailto' link resolution."
            }
            
        return JsonResponse({"status": "success", "jobs": history, "how_it_scrapes": how_it_scrapes})
    except Institution.DoesNotExist:
        return JsonResponse({"status": "error", "message": "College not found in database."})


@login_required(login_url="/login/")
@user_passes_test(is_main_admin, login_url="/login/")
def rescrape_college(request):
    """Re-scrape a single college by its URL.
    POST body: { college_url: 'https://www.psgtech.edu' }
    """
    if request.method != "POST":
        return JsonResponse({"status": "error", "message": "POST required."})
    if _scrape_job["running"]:
        return JsonResponse({"status": "busy", "message": "A scrape is already running."})

    college_url = request.POST.get("college_url", "").strip()
    if not college_url:
        return JsonResponse({"status": "error", "message": "college_url is required."})

    try:
        inst = Institution.objects.get(college_url=college_url)
    except Institution.DoesNotExist:
        key  = college_url.replace("https://", "").replace("http://", "").replace("www.", "")
        inst = Institution.objects.filter(college_url__icontains=key).first()
        if not inst:
            return JsonResponse({"status": "error", "message": f"No institution found for '{college_url}'."})

    # Reset score so worker picks it up
    inst.score = None
    inst.save(update_fields=["score"])

    # Reset in-memory slot
    slot = next((c for c in _scrape_job["colleges"] if c.get("id") == inst.institution_id), None)
    if slot:
        slot.update({"status": "pending", "logs": [], "faculty_found": 0, "depts_found": 0, "placement": False, "score": None})
    else:
        # If not in live tracker (e.g. scraped in past), add it back so logs stream!
        _scrape_job["colleges"].append({
            "id": inst.institution_id,
            "name": inst.college_name,
            "url": inst.college_url,
            "status": "pending",
            "logs": [],
            "faculty_found": 0,
            "depts_found": 0,
            "placement": False,
            "score": None
        })

    t = threading.Thread(target=_run_scrape_with_tracking, args=(inst.institution_id, request.user.id), daemon=True)
    t.start()
    return JsonResponse({"status": "started", "inst_id": inst.institution_id, "message": f"Re-scrape started for {inst.college_name}."})



# ─────────────────────────────────────────────────────────────
# INSTITUTION DETAIL
# ─────────────────────────────────────────────────────────────


@login_required(login_url="/login/")
@user_passes_test(is_any_role, login_url="/login/")
def institution_detail(request, institution_id):
    institution = get_object_or_404(Institution, institution_id=institution_id)

    grouped_faculty = []
    for dept in institution.departments.all():
        all_fac = dept.faculty.all()

        # Find HOD
        hod = all_fac.filter(
            models.Q(designation__icontains="hod")
            | models.Q(designation__icontains="head")
        ).first()

        if not hod:
            hod = all_fac.filter(designation__icontains="Professor").first()

        # Up to 2 other senior staff
        exclude_id = hod.faculty_id if hod else -1
        seniors = list(all_fac.exclude(faculty_id=exclude_id)[:2])

        if hod or seniors:
            grouped_faculty.append(
                {
                    "dept_name": dept.department_name,
                    "hod": hod,
                    "seniors": seniors,
                }
            )

    # FIX 7: related_name changed to placement_officer (singular)
    placement_officer = getattr(institution, "placement_officer", None)

    return render(
        request,
        "aiis_core/institution_detail.html",
        {
            "institution": institution,
            "grouped_faculty": grouped_faculty,
            "placement_officer": placement_officer,
            "is_main_admin": is_main_admin(request.user),
        },
    )


# ─────────────────────────────────────────────────────────────
# DELETE
# ─────────────────────────────────────────────────────────────


@login_required(login_url="/login/")
@user_passes_test(is_main_admin, login_url="/login/")
def edit_institution(request, institution_id):
    institution = get_object_or_404(Institution, institution_id=institution_id)
    if request.method == "POST":
        institution.college_name = request.POST.get("college_name")
        institution.college_url = request.POST.get("college_url")
        institution.save()
        return JsonResponse(
            {"status": "success", "message": "Institution updated successfully."}
        )
    return JsonResponse({"status": "error", "message": "Invalid request method."})


@login_required(login_url="/login/")
@user_passes_test(is_main_admin, login_url="/login/")
def bulk_delete_institutions(request):
    if request.method == "POST":
        selected_ids = request.POST.getlist("selected_ids")
        if selected_ids:
            count = Institution.objects.filter(
                institution_id__in=selected_ids
            ).delete()[0]
            messages.success(request, f"Deleted {count} institution(s).")
        else:
            messages.warning(request, "No institutions selected.")
    return redirect(request.META.get("HTTP_REFERER", "institution_list"))


# ─────────────────────────────────────────────────────────────
# USER MANAGEMENT
# ─────────────────────────────────────────────────────────────


@login_required(login_url="/login/")
@user_passes_test(is_main_admin, login_url="/login/")
def user_list(request):
    from django.contrib.auth.models import User

    users = User.objects.all().select_related("userprofile").order_by("-id")
    return render(
        request,
        "aiis_core/user_list.html",
        {
            "users": users,
            "currentUser": request.user,
        },
    )


@login_required(login_url="/login/")
@user_passes_test(is_main_admin, login_url="/login/")
def add_user(request):
    from django.contrib.auth.models import User
    from aiis_core.models import UserProfile

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "").strip()
        role = request.POST.get("role", "").strip()

        if not username or not password or not role:
            messages.error(request, "Please fill in all fields.")
        elif User.objects.filter(username=username).exists():
            messages.error(request, f'Username "{username}" already exists.')
        else:
            try:
                user = User.objects.create_user(username=username, password=password)
                UserProfile.objects.create(
                    user=user, role=role, plain_password=password
                )
                messages.success(request, f'User "{username}" created successfully.')
                return redirect("user_list")
            except Exception as e:
                messages.error(request, f"Error creating user: {str(e)}")

    return render(request, "aiis_core/add_user.html")


@login_required(login_url="/login/")
@user_passes_test(is_main_admin, login_url="/login/")
def delete_user(request, user_id):
    from django.contrib.auth.models import User

    user_to_del = get_object_or_404(User, id=user_id)

    if user_to_del == request.user:
        messages.error(request, "You cannot delete yourself.")
    elif user_to_del.is_superuser:
        messages.error(request, "Superusers cannot be deleted through this interface.")
    else:
        username = user_to_del.username
        user_to_del.delete()
        messages.success(request, f'User "{username}" deleted.')

    return redirect("user_list")


# ─────────────────────────────────────────────────────────────
# AUTH
# ─────────────────────────────────────────────────────────────


def login_view(request):
    if request.user.is_authenticated:
        return redirect("institution_list")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "").strip()
        role = request.POST.get("role", "").strip()

        user = authenticate(request, username=username, password=password)
        if user:
            if user.is_superuser:
                login(request, user)
                return redirect("institution_list")
            elif hasattr(user, "userprofile") and user.userprofile.role == role:
                login(request, user)
                return redirect("institution_list")
            else:
                messages.error(request, "You do not have the required role assigned.")
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, "aiis_core/login.html")


def logout_view(request):
    logout(request)
    return redirect("login")


# REAL-TIME STREAMING REMOVED


# ─────────────────────────────────────────────────────────────
# SETTINGS
# ─────────────────────────────────────────────────────────────


@login_required(login_url="/login/")
@user_passes_test(is_any_role, login_url="/login/")
def settings_view(request):
    if request.method == "POST":
        new_pw = request.POST.get("password", "").strip()
        scoring_mode = request.POST.get("scoring_mode", "rule_base")

        from aiis_core.models import UserProfile
        from django.contrib.auth import update_session_auth_hash

        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        profile.scoring_mode = scoring_mode

        if new_pw:
            request.user.set_password(new_pw)
            request.user.save()
            profile.plain_password = new_pw
            update_session_auth_hash(request, request.user)

        profile.save()
        messages.success(request, "Settings updated successfully.")

    return render(
        request,
        "aiis_core/settings.html",
        {"is_main_admin": is_main_admin(request.user)},
    )


@login_required(login_url="/login/")
@user_passes_test(is_main_admin, login_url="/login/")
def delete_institution(request, institution_id):
    try:
        # Use filter().delete() for higher robustness with CASCADE
        deleted_count, _ = Institution.objects.filter(institution_id=institution_id).delete()
        if deleted_count:
            messages.success(request, "Institution deleted successfully.")
        else:
            messages.error(request, "Institution profile not found.")
    except Exception as e:
        messages.error(request, f"Purge Error: {str(e)}")

    return redirect("scrape_jobs")


@login_required(login_url="/login/")
def intelligence_hub(request):
    from aiis_core.models import Institution, UserProfile
    
    if request.method == "POST" and "toggle_score_mode" in request.POST:
        new_mode = request.POST.get("scoring_mode")
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        profile.scoring_mode = new_mode
        profile.save()
        messages.success(request, f"Scoring Engine switched to {profile.get_scoring_mode_display()}")
        return redirect("intelligence_hub")

    from aiis_core.intelligence_engine import run_intelligence_engine
    if request.method == "POST" and "recalculate" in request.POST:
        inst_id = request.POST.get("institution_id")
        s_mode = request.user.userprofile.scoring_mode if hasattr(request.user, 'userprofile') else 'rule_base'
        run_intelligence_engine(inst_id, scoring_mode=s_mode)
        messages.success(request, "Analytics recalculated successfully.")
        return redirect("intelligence_hub")

    institutions = Institution.objects.all().order_by("-score")
    return render(request, "aiis_core/intelligence_hub.html", {
        "institutions": institutions,
        "scoring_mode": request.user.userprofile.scoring_mode if hasattr(request.user, "userprofile") else "rule_base"
    })


