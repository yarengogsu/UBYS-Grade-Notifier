import time
import requests
from bs4 import BeautifulSoup
import winsound

COOKIES_STR = (
    "BURAYA_KENDI_COOKIE_BILGILERINIZI_GIRIN"
)

GRADES_URL = "URL_BURAYA"
TRANSCRIPT_URL = "URL_BURAYA"

def play_sound_windows():
    freq = 440
    duration = 1000
    winsound.Beep(freq, duration)

def fetch_table(url):
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Cookie": COOKIES_STR
    }
    resp = requests.get(url, headers=headers)
    if resp.status_code != 200:
        print(f"Page could not be fetched from {url}, status code: {resp.status_code}")
        return []
    soup = BeautifulSoup(resp.text, "html.parser")
    table = soup.find("table")
    if not table:
        print(f"No table found at {url}.")
        return []
    rows = table.find_all("tr")
    table_lines = []
    for row in rows:
        cells = row.find_all(["td", "th"])
        line_text = " | ".join(cell.get_text(strip=True) for cell in cells)
        table_lines.append(line_text)
    return table_lines

def compare_tables(old_lines, new_lines, page_name):
    changes = []
    length = min(len(old_lines), len(new_lines))
    for i in range(length):
        if old_lines[i] != new_lines[i]:
            changes.append(f"[{page_name}] Row {i + 1} CHANGED: {new_lines[i]}")
    if len(new_lines) > len(old_lines):
        for i in range(len(old_lines), len(new_lines)):
            changes.append(f"[{page_name}] NEW row added: {new_lines[i]}")
    if len(old_lines) > len(new_lines):
        changes.append(f"[{page_name}] Some rows may have been removed.")
    return changes

def main():
    print("Fetching initial data for both pages...")
    old_lines_grades = fetch_table(GRADES_URL)
    old_lines_transcript = fetch_table(TRANSCRIPT_URL)

    if not old_lines_grades:
        print("Grades table is empty or inaccessible at startup.")
    if not old_lines_transcript:
        print("Transcript table is empty or inaccessible at startup.")

    while True:
        time.sleep(300)  # every 15 minutes
        new_lines_grades = fetch_table(GRADES_URL)
        new_lines_transcript = fetch_table(TRANSCRIPT_URL)

        changes_grades = compare_tables(old_lines_grades, new_lines_grades, "GRADES")
        changes_transcript = compare_tables(old_lines_transcript, new_lines_transcript, "TRANSCRIPT")

        all_changes = changes_grades + changes_transcript
        if all_changes:
            print("Changes detected:")
            for change in all_changes:
                print(" -", change)
            play_sound_windows()
            old_lines_grades = new_lines_grades
            old_lines_transcript = new_lines_transcript
        else:
            print("No changes in either page.")

if __name__ == "__main__":
    main()
