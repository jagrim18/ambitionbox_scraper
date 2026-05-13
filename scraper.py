import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import re

# Headers
headers = {
    "User-Agent": "Mozilla/5.0"
}

# Base URL
base_url = "https://www.ambitionbox.com"

# Store all companies
companies_data = []

# Loop through first 5 pages
for page in range(1, 6):

    print(f"\nScraping Page {page}...")

    url = f"{base_url}/list-of-companies?page={page}"

    try:
        response = requests.get(url, headers=headers)

        soup = BeautifulSoup(response.text, "html.parser")

    except Exception as e:
        print("Error:", e)
        continue

    # Find all company cards
    company_cards = soup.find_all(
        "div",
        class_="companyCardWrapper"
    )

    print("Companies Found:", len(company_cards))

    # Loop through companies
    for company in company_cards:

        # COMPANY NAME
        try:
            name = company.find(
                "h2",
                class_="companyCardWrapper__companyName"
            ).text.strip()

        except:
            name = "N/A"

        # PROFILE URL
        profile_link = "N/A"

        try:
            company_html = str(company)

            match = re.search(
                r'https://www\.ambitionbox\.com/overview/[^"]+',
                company_html
            )

            if match:
                profile_link = match.group(0)

        except Exception as e:
            print("Link Error:", e)

        print("Scraping:", name)
        print("Profile:", profile_link)

        # Default values
        rating = "N/A"
        reviews = "N/A"
        industry = "N/A"
        description = "N/A"

        job_security = "N/A"
        skill_development = "N/A"
        work_life_balance = "N/A"
        salary_benefits = "N/A"

        # VISIT PROFILE PAGE
        if profile_link != "N/A":

            try:
                profile_response = requests.get(
                    profile_link,
                    headers=headers
                )

                profile_soup = BeautifulSoup(
                    profile_response.text,
                    "html.parser"
                )

                # OVERALL RATING
                try:
                    rating_div = profile_soup.find(
                        "div",
                        class_="rating_text"
                    )

                    if rating_div:
                        rating = rating_div.text.strip()

                except:
                    pass

                # TOTAL REVIEWS
                try:
                    review_text = profile_soup.find(
                        string=lambda text:
                        text and "reviews" in text.lower()
                    )

                    if review_text:
                        reviews = review_text.strip()

                except:
                    pass

                # INDUSTRY
                try:
                    industry_span = profile_soup.find(
                        "span",
                        class_="companyCardWrapper__interLinking"
                    )

                    if industry_span:
                        industry = industry_span.text.strip()

                except:
                    pass

                # DESCRIPTION
                try:
                    paragraphs = profile_soup.find_all("p")

                    for p in paragraphs:

                        text = p.text.strip()

                        if len(text) > 80:

                            description = text
                            break

                except:
                    pass

                # KEY RATINGS
                try:
                    all_text = profile_soup.get_text()

                    if "Job Security" in all_text:
                        job_security = "Available"

                    if "Skill Development" in all_text:
                        skill_development = "Available"

                    if "Work Life Balance" in all_text:
                        work_life_balance = "Available"

                    if "Salary & Benefits" in all_text:
                        salary_benefits = "Available"

                except:
                    pass

            except Exception as e:
                print("Profile Error:", e)

        # STORE DATA
        companies_data.append({
            "Company Name": name,
            "Profile URL": profile_link,
            "Overall Rating": rating,
            "Total Reviews": reviews,
            "Industry": industry,
            "Description": description,
            "Job Security": job_security,
            "Skill Development": skill_development,
            "Work Life Balance": work_life_balance,
            "Salary & Benefits": salary_benefits
        })

        # Delay
        time.sleep(2)

# CREATE DATAFRAME
df = pd.DataFrame(companies_data)

# SAVE CSV
df.to_csv("companies.csv", index=False)

# SAVE EXCEL
df.to_excel("companies.xlsx", index=False)

print("\nScraping Completed Successfully!")
print("Files Saved:")
print("companies.csv")
print("companies.xlsx")

print(df.head())