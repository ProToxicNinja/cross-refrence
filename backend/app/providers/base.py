class ProviderResult:
    def __init__(self, text, attribution=None):
        self.text = text
        self.attribution = attribution

class BaseProvider:
    async def fetch(self, verse_key: str, translation_code: str) -> ProviderResult:
        raise NotImplementedError
