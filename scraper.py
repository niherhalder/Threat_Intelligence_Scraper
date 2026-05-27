import requests
from bs4 import BeautifulSoup
import csv
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from openpyxl.utils import get_column_letter

csv_file = "threats.csv"
excel_file = "threats.xlsx"
report_file = "threat_report.txt"

sources = [
    {
        "name": "The Hacker News",
        "url": "https://thehackernews.com/",
        "tag": "a",
        "class": "story-link",
        "limit": 5
    },
    {
        "name": "Krebs on Security",
        "url": "https://krebsonsecurity.com/",
        "tag": "h2",
        "class": "entry-title",
        "limit": 5
    },
    {
        "name": "SecurityWeek",
        "url": "https://www.securityweek.com/",
        "tag": "h3",
        "class": None,
        "limit": 5
    }
]

headers = {
    "User-Agent": "Mozilla/5.0"
}

all_articles = []

for source in sources:
    try:
        response = requests.get(source["url"], headers=headers, timeout=10)

        if response.status_code != 200:
            print(f"{source['name']}: Failed. Status code: {response.status_code}")
            continue

        soup = BeautifulSoup(response.text, "html.parser")
        articles_found = 0

        if source["class"]:
            items = soup.find_all(source["tag"], class_=source["class"])
        else:
            items = soup.find_all(source["tag"])

        for item in items:
            if articles_found >= source["limit"]:
                break

            title = item.get_text(strip=True)

            link = ""
            if item.name == "a":
                link = item.get("href", "")
            else:
                a_tag = item.find("a")
                if a_tag:
                    link = a_tag.get("href", "")

            if title and link:
                if link.startswith("/"):
                    link = source["url"].rstrip("/") + link

                all_articles.append({
                    "Source": source["name"],
                    "Title": title,
                    "Link": link,
                    "Collection Time": datetime.now().strftime("%Y-%m-%d %H:%M")
                })

                articles_found += 1

        print(f"{source['name']}: Collected {articles_found} articles.")

    except Exception as e:
        print(f"{source['name']}: Error occurred - {e}")


# Save CSV file
with open(csv_file, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=["Source", "Title", "Link", "Collection Time"]
    )
    writer.writeheader()
    writer.writerows(all_articles)


# Save Excel file with auto column width
workbook = Workbook()
sheet = workbook.active
sheet.title = "Threat Intelligence"

headers_row = ["Source", "Title", "Link", "Collection Time"]
sheet.append(headers_row)

for article in all_articles:
    sheet.append([
        article["Source"],
        article["Title"],
        article["Link"],
        article["Collection Time"]
    ])

# Header styling
for cell in sheet[1]:
    cell.font = Font(bold=True)
    cell.alignment = Alignment(horizontal="center")

# Auto-adjust column width
for column in sheet.columns:
    max_length = 0
    column_letter = get_column_letter(column[0].column)

    for cell in column:
        if cell.value:
            max_length = max(max_length, len(str(cell.value)))

    adjusted_width = min(max_length + 3, 80)
    sheet.column_dimensions[column_letter].width = adjusted_width

# Wrap long text
for row in sheet.iter_rows():
    for cell in row:
        cell.alignment = Alignment(wrap_text=True, vertical="top")

workbook.save(excel_file)


# Save formatted report
report = f"""
==================================================
        THREAT INTELLIGENCE COLLECTION REPORT
==================================================

Generated Time:
{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

SUMMARY
--------------------------------------------------
Total Sources Checked      : {len(sources)}
Total Articles Collected   : {len(all_articles)}

THREAT INTELLIGENCE SOURCES
--------------------------------------------------
"""

for index, source in enumerate(sources, start=1):
    report += f"{index}. {source['name']}\n"
    report += f"   {source['url']}\n\n"

report += f"""
OUTPUT FILES
--------------------------------------------------
CSV Output     : {csv_file}
Excel Output   : {excel_file}
Report Output  : {report_file}

NOTE
--------------------------------------------------
This tool collects recent cybersecurity threat intelligence
from multiple public security news sources and exports the
results into structured CSV and Excel formats.

==================================================
"""

with open(report_file, "w", encoding="utf-8") as file:
    file.write(report)

print("\nThreat intelligence collection completed.")
print(f"Total articles collected: {len(all_articles)}")
print(f"Saved CSV as {csv_file}")
print(f"Saved Excel as {excel_file}")
print(f"Saved report as {report_file}")