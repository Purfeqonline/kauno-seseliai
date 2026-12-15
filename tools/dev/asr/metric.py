import re, difflib
NUM=re.compile(r'^(\d+|vien|du$|dvi|tri|trys|ketur|penk|šeš|septyn|aštuon|devyn|dešimt|dvylik|trylik|šimt|tūkstan|pirm|antr|treč|ketvirt|pusę|pusė|ketvirtis)')
def clean(words): return ''.join(w for w in words if w!='∅' and not NUM.match(w))
def score(exp_words, heard_words):
    a=clean(exp_words); b=clean(heard_words)
    if not a: return 1.0
    return difflib.SequenceMatcher(None,a,b).ratio()
