from .pd import BibleAPIProvider
from .esv import ESVProvider

def registry():
    pd = BibleAPIProvider()
    reg = {
        'KJV1769': pd,
        'ASV1901': pd,
        'WEB': pd,
        'ESV2016': ESVProvider(),  # requires key
        'NIV2011': None,
        'NRSVUE2021': None,
        'NET2e': None,
        'NASB2020': None,
    }
    return reg

def configured():
    r = registry()
    return {k: (v is not None) for k, v in r.items()}
