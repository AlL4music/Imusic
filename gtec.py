"""
G-TEC (g-tec.sk) – sklad u dodávateľa (2026-12-17, Peter: „G-TEC sa synchronizoval na základe robots.txt“).
robots.txt -> Sitemap https://www.g-tec.sk/sitemap.xml -> produktové stránky.
SKU = posledná časť URL (rovnaká ako náš oc_product_code SKU, napr. beyerdynamic-tg-v90r-demo-).
Sklad hlavného produktu = text medzi <h1> a tlačidlom košíka/dopytu:
  „Na sklade“ -> 1;  „Na objednávku“ / „dodávka zvyčajne do N dní“ -> 0;  iný/žiadny stav -> riadok sa nezapíše.
Kategórie a iné stránky (bez košíka/dopytu) sa preskočia.
"""
import re
from bs4 import BeautifulSoup
from base_scraper import BaseScraper, ScraperConfig

IN_STOCK = re.compile(r'^na sklade$', re.I)
OUT = re.compile(r'^(na objednávku|dodávka zvyčajne do \d+ (dní|týžd\w*)|nedostupné|vypredané)$', re.I)


class ScraperGtec(BaseScraper):
    def get_sitemap_urls(self):
        urls = super().get_sitemap_urls()
        # produkty sú na 1. úrovni (https://www.g-tec.sk/<slug>)
        return [u for u in urls if u.count('/') == 3 and not u.rstrip('/').endswith('g-tec.sk')]

    def parse_product(self, soup: BeautifulSoup, url: str):
        html = str(soup)
        a = html.find('<h1')
        b = html.find('id="button-cart"')
        if b < 0:
            b = html.find('id="produkt-dopyt-wrapper"')
        if a < 0 or b < a:
            return None   # nie je produktová stránka
        h1 = soup.find('h1')
        nazov = h1.get_text(strip=True) if h1 else ''
        seg = BeautifulSoup(html[a:b], 'html.parser')
        stav = None
        for t in seg.stripped_strings:
            t = re.sub(r'\s+', ' ', t).strip()
            if IN_STOCK.match(t):
                stav = 1; break
            if OUT.match(t):
                stav = 0; break
        if stav is None:
            return None
        sku = url.rstrip('/').rsplit('/', 1)[-1]
        return {'SKU': sku, 'Nazov': nazov, 'Pocet_ks': stav}


if __name__ == "__main__":
    config = ScraperConfig(
        sitemap_url='https://www.g-tec.sk/sitemap.xml',   # z https://www.g-tec.sk/robots.txt
        output_file='stock/gtec_sklad.csv',
        max_workers=3,
        delay=0.5,
    )
    ScraperGtec(config).run()
