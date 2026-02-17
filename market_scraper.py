import requests
from bs4 import BeautifulSoup
from collections import Counter
import re

HEADERS = {"User-Agent": "Mozilla/5.0"}

def clean_skill(text):
    return re.sub(r"[^a-zA-Z0-9+#]", "", text.lower())

def fetch_remoteok_jobs(keyword="data scientist"):
    url = f"https://remoteok.com/remote-{keyword.replace(' ','-')}-jobs"
    response = requests.get(url, headers=HEADERS)

    skills = []

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, "html.parser")
        tags = soup.find_all("div", class_="tag")

        for tag in tags:
            skill = clean_skill(tag.text.strip())
            if len(skill) > 2:
                skills.append(skill)

    return skills


def extract_top_market_skills(keyword="data scientist", top_n=30):
    skills = fetch_remoteok_jobs(keyword)

    if not skills:
        return [], {}

    skill_freq = Counter(skills)
    top_skills = skill_freq.most_common(top_n)

    skill_list = [skill for skill, freq in top_skills]
    skill_freq_dict = dict(top_skills)

    return skill_list, skill_freq_dict
