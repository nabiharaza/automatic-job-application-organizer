from job_parser import parse_job_from_url
import json

# Test URL 1: Greenhouse direct
url1 = "https://job-boards.greenhouse.io/gomotive/jobs/8371597002"

# Test URL 2: Embedded Greenhouse
url2 = "https://coreweave.com/careers/job?4652240006&board=coreweave&gh_jid=4652240006"

print("=" * 60)
print("Testing URL 1: Greenhouse Direct")
print("=" * 60)
job1 = parse_job_from_url(url1)
print(f"Company: {job1.get('company')}")
print(f"Title: {job1.get('title')}")
print(f"Responsibilities: {len(job1.get('responsibilities', []))} items")
if job1.get('responsibilities'):
    print(f"  First 300 chars: {str(job1['responsibilities'][0])[:300]}...")
print(f"Required: {len(job1.get('required', []))} items")
if job1.get('required'):
    for i, req in enumerate(job1['required'][:3]):
        print(f"  {i+1}. {req[:100]}...")
print(f"Preferred: {len(job1.get('preferred', []))} items")

print("\n" + "=" * 60)
print("Testing URL 2: Embedded Greenhouse (CoreWeave)")
print("=" * 60)
job2 = parse_job_from_url(url2)
print(f"Company: {job2.get('company')}")
print(f"Title: {job2.get('title')}")
print(f"Responsibilities: {len(job2.get('responsibilities', []))} items")
if job2.get('responsibilities'):
    print(f"  First 300 chars: {str(job2['responsibilities'][0])[:300]}...")
print(f"Required: {len(job2.get('required', []))} items")
if job2.get('required'):
    for i, req in enumerate(job2['required'][:3]):
        print(f"  {i+1}. {req[:100]}...")
print(f"Preferred: {len(job2.get('preferred', []))} items")

print("\n" + "=" * 60)
print("Raw text sample for URL 2:")
print("=" * 60)
print(job2.get('raw_text', '')[:1500])





