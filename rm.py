import os
import django

# Set up the Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'monface.settings')
django.setup()

from core.models import Cursus, Job, Campus, Faculty

def run_setup():
    print("--- Initializing HamzApp System Options ---")

    # 1. Create Cursus Options
    cursus_names = ['IDIA (S3)', 'SMI', 'SMA', 'IDAA']
    for title in cursus_names:
        Cursus.objects.get_or_create(title=title)
    print(f"Added {len(cursus_names)} Cursus options.")

    # 2. Create Job Titles
    job_titles = ['Professor', 'Administrator', 'Technical Staff', 'Researcher']
    for title in job_titles:
        Job.objects.get_or_create(title=title)
    print(f"Added {len(job_titles)} Job titles.")

    # 3. Create Campus Locations
    campuses = [
        {'name': 'Al Qods Campus', 'address': 'Oujda, Morocco'},
        {'name': 'Technical Campus', 'address': 'Boulevard Mohammed V, Oujda'}
    ]
    for c in campuses:
        Campus.objects.get_or_create(name=c['name'], address=c['address'])
    print(f"Added {len(campuses)} Campus locations.")

    # 4. Create Faculties
    faculties = [
        {'name': 'Faculty of Science', 'color': 'Blue'},
        {'name': 'FST', 'color': 'Red'}
    ]
    for f in faculties:
        Faculty.objects.get_or_create(name=f['name'], color=f['color'])
    
    print("--- System Ready for User Registration ---")

if __name__ == '__main__':
    run_setup()