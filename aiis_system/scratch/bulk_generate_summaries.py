import os
import django
import sys

# Add the project root to sys.path
sys.path.append(os.getcwd())

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'aiis_system.settings')
django.setup()

from aiis_core.models import Institution
from aiis_core.scraper_advanced import generate_ai_summary

# Query institutions that have been scraped but lack a summary
institutions = Institution.objects.exclude(score__isnull=True).filter(ai_summary__isnull=True) | \
               Institution.objects.exclude(score__isnull=True).filter(ai_summary='')

print(f"Found {institutions.count()} institutions needing summaries.")

for inst in institutions:
    print(f"Generating summary for {inst.college_name}...")
    try:
        success = generate_ai_summary(inst)
        if success:
            print(f"  [SUCCESS] Successfully generated.")
        else:
            print(f"  [FAILED] Failed (Check API key or Logs).")
    except Exception as e:
        print(f"  [ERROR] Error: {str(e)}")

print("\nAll tasks finished. You can now refresh your dashboard.")
