import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

class WebsiteScanner:
    def __init__(self, base_url, max_pages=50):
        self.base_url = base_url
        self.visited = set()
        self.to_visit = set([base_url])
        self.max_pages = max_pages

    def scan(self):
        scanned_pages = []
        while self.to_visit and len(scanned_pages) < self.max_pages:
            url = self.to_visit.pop()
            if url in self.visited:
                continue
            try:
                response = requests.get(url)
                response.raise_for_status()
                page_content = response.text
                scanned_pages.append(url)
                self.visited.add(url)
                self._find_links(page_content, url)
                print(f"Scanned: {url}")
            except requests.RequestException as e:
                print(f"Failed: {url} ({e})")
        return scanned_pages

    def _find_links(self, html, current_url):
        soup = BeautifulSoup(html, 'html.parser')
        for link_tag in soup.find_all('a', href=True):
            href = link_tag['href']
            url = urljoin(current_url, href)
            if urlparse(url).netloc == urlparse(self.base_url).netloc:  # Stay on the same site
                if url not in self.visited:
                    self.to_visit.add(url)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Scans a website for internal links.")
    parser.add_argument("url", help="URL of the website to scan")
    parser.add_argument("--max-pages", type=int, default=50, help="Maximum pages to scan")
    args = parser.parse_args()

    scanner = WebsiteScanner(args.url, max_pages=args.max_pages)
    scanned = scanner.scan()
    print(f"Scanned {len(scanned)} pages.")
