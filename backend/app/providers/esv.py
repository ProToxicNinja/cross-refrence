import os, httpx
from .base import BaseProvider, ProviderResult

BOOK_MAP = {'LEV':'Leviticus','ISA':'Isaiah','1CO':'1 Corinthians','ROM':'Romans','MRK':'Mark','1JN':'1 John'}

def key_to_ref(verse_key: str) -> str:
    b, c, v = verse_key.split('.')
    return f"{BOOK_MAP.get(b,b)} {c}:{v}"

class ESVProvider(BaseProvider):
    async def fetch(self, verse_key: str, translation_code: str) -> ProviderResult:
        token = os.getenv('ESV_API_KEY')
        if not token: return ProviderResult(None, 'ESV API key not configured')
        ref = key_to_ref(verse_key)
        url = f"https://api.esv.org/v3/passage/text/?q={ref}&include-footnotes=false&include-headings=false&include-verse-numbers=false&include-short-copyright=false"
        headers = {'Authorization': f'Token {token}'}
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.get(url, headers=headers)
        if r.status_code != 200: return ProviderResult(None, f'ESV API error {r.status_code}')
        j = r.json(); passages = j.get('passages', [])
        text = passages[0].strip().replace('\n',' ') if passages else None
        return ProviderResult(text, 'Text from ESV via Crossway API')
