import requests
from bs4 import BeautifulSoup

API_KEY = os.getenv("SCRAPER_API_KEY")

def get_scraped_html(url):
    response = requests.get(
        'http://api.scraperapi.com',
        params={'api_key': API_KEY, 'url': url}
    )
    response.raise_for_status()
    return response.text

def parse_internships(html):
    soup = BeautifulSoup(html, 'html.parser')
    internships = []

    tables = soup.find_all('table')
    for table in tables:
        rows = table.find_all('tr')[1:]  # skip header row
        for row in rows:
            cols = row.find_all('td')
            if len(cols) >= 5:
                company = cols[0].text.strip()
                position = cols[1].text.strip()
                # modify our link finding strategy
                link = ''
                for col in cols:
                    a = col.find('a')
                    if a and a.has_attr('href'):
                        link = a['href']
                        break
                internships.append((company, position, link))
    return internships
