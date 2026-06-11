import sys; sys.stdout.reconfigure(encoding='utf-8')
from aiis_core.scraper_manifest_4colleges import scrape_psgcas, scrape_kongu, scrape_psgtech

def test_all():
    print("Testing PSGCAS...")
    res1 = scrape_psgcas()
    print(f"PSGCAS Depts: {len(res1.get('departments', []))}, Faculty: {len(res1.get('faculty', []))}")

    print("Testing Kongu...")
    res2 = scrape_kongu()
    print(f"Kongu Depts: {len(res2.get('departments', []))}, Faculty: {len(res2.get('faculty', []))}")

    print("Testing PSGTECH...")
    res3 = scrape_psgtech()
    print(f"PSGTECH Depts: {len(res3.get('departments', []))}, Faculty: {len(res3.get('faculty', []))}")

if __name__ == "__main__":
    test_all()
