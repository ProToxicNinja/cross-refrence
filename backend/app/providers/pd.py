import httpx
from .base import BaseProvider, ProviderResult

BOOK_MAP = {'LEV':'Leviticus','ISA':'Isaiah','1CO':'1 Corinthians','ROM':'Romans','MRK':'Mark','1JN':'1 John'}

def key_to_ref(verse_key: str) -> str:
    b, c, v = verse_key.split('.')
    return f"{BOOK_MAP.get(b,b)} {c}:{v}"

class BibleAPIProvider(BaseProvider):
    code_map = {'KJV1769':'kjv','ASV1901':'asv','WEB':'web'}
    async def fetch(self, verse_key: str, translation_code: str) -> ProviderResult:
        ver = self.code_map.get(translation_code)
        if not ver:
            return ProviderResult(None, 'Translation not supported by Bible-API.com')
        ref = key_to_ref(verse_key)
        url = f"https://bible-api.com/{ref}?translation={ver}"
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.get(url)
        if r.status_code != 200:
            return ProviderResult(None, f'Bible-API error {r.status_code}')
        j = r.json()
        text = j.get('text','').strip().replace('\n',' ')
        return ProviderResult(text, f'Text from {ver.upper()} via Bible-API.com')
