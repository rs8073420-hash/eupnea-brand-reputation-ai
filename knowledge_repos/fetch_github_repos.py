import urllib.request
import re

repos = [
    ("mmccaff/PlacesToPostYourStartup", "https://raw.githubusercontent.com/mmccaff/PlacesToPostYourStartup/master/README.md"),
    ("mahseema/awesome-saas-directories", "https://raw.githubusercontent.com/mahseema/awesome-saas-directories/main/README.md"),
    ("avinash201199/Awesome-Startup-Launch", "https://raw.githubusercontent.com/avinash201199/Awesome-Startup-Launch/main/README.md"),
    ("alvinunreal/awesome-submitlist", "https://raw.githubusercontent.com/alvinunreal/awesome-submitlist/main/README.md")
]

def fetch_and_analyze():
    print("=== FETCHING TOP GITHUB STARTUP DIRECTORY REPOSITORIES ===")
    for name, url in repos:
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=10) as resp:
                content = resp.read().decode('utf-8', errors='ignore')
                links = re.findall(r'https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}[^\s\)\]\>]*', content)
                domains = set()
                for link in links:
                    m = re.match(r'https?://(?:www\.)?([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', link)
                    if m:
                        d = m.group(1).lower()
                        if not any(x in d for x in ['github.com', 'twitter.com', 'x.com', 'linkedin.com', 'medium.com', 'img.shields.io']):
                            domains.add(d)
                print(f"Repo: {name}")
                print(f"  Total Links Found: {len(links)}")
                print(f"  Unique Domains Extracted: {len(domains)}")
                sample = list(domains)[:5]
                print(f"  Sample Domains: {sample}")
                print("-" * 50)
        except Exception as e:
            print(f"Failed to fetch {name}: {e}")

if __name__ == '__main__':
    fetch_and_analyze()
