"""Builds the computer's word knowledge for Same Page (/same-page). See README.md here.

usage: python3 build.py numberbatch-en-19.08.txt.gz bad_words.txt OUT_DIR
needs: pip install numpy wordfreq nltk, plus the NLTK "wordnet" corpus
"""
import gzip, json, os, re, sys
import numpy as np
from nltk.corpus import wordnet as wn
from wordfreq import zipf_frequency

DIMS = 96
HERE = os.path.dirname(os.path.abspath(__file__))
STOP = set('a an and are as at be by do for from get go have he her his i in is it its make my not of off on one or our out she so that '
           'the their them they this to up us was we were with you your'.split())
# never said by the computer: grim or adult words, and words too vague to be a satisfying match
SKIP = set('''abortion abuse addict adultery assault bastard bitch bomb bombing boob brothel butt cancer casualty cocaine condom corpse crap
cunt damn death devil drug genocide gore gun hell heroin hooker holocaust homicide hostage jerk killer killing massacre masturbation meth murder
murderer nazi nude orgasm overdose penis pervert pimp porn prostitute prostitution rape rapist rifle semen sex slave slavery slut sperm suicide
terror terrorism terrorist testicle torture vagina whore anus erection fetish incest intercourse libido lynch molest negro puberty
thing stuff way kind sort lot bit someone something anything nothing everything everyone anyone somebody nobody anybody while can why being
example part instance case fact regard sake bunch whole other same none non pro con per mid ex etc ok okay hey yeah wow oh eh ha uh um
today tomorrow yesterday tonight here there now then how what who when where
anna maria tom beck clarence afghan para tore bent nova dude
are shook sexist homeless firing granny posting tier cent guy precinct penetration medium despite racist percent will virgin khan mayo dug feat mag advent item
element type component entity function functionality severity cannabis'''.split())
# -ing words worth saying; the rest ("running", "sensing") are mostly verbs
ING = set('''king ring wing spring string building wedding painting morning evening ceiling clothing lightning pudding boxing cooking fishing swimming
shopping camping skiing cycling surfing dancing singing skating bowling wrestling racing hunting sailing diving baking gardening parking
gambling knitting hiking earring duckling pudding dumpling herring sibling icing frosting topping stuffing gathering sting swing sling'''.split())
CONCRETE = {'noun.' + x for x in 'animal artifact food plant object body phenomenon person substance'.split()}
freq = lambda w: zipf_frequency(w.replace('_', ' '), 'en')


def main(src, bad_file, out):
    bad = {l.strip().lower().replace(' ', '_') for l in open(bad_file) if l.strip()}
    first = {w.strip().lower() for w in re.split(r'[\s,]+', open(os.path.join(HERE, '..', 'firstnames.txt')).read())}

    def keep(k):   # words the computer understands when the player types them
        if not re.fullmatch(r"[a-z][a-z0-9_]*|[0-9]{1,4}", k) or k in bad or len(k) > 26: return False
        p = k.split('_')
        if len(p) == 1: return freq(k) >= 3.05
        return len(p) <= 3 and not set(p) & bad and bool(wn.lemmas(k)) and freq(k) >= 3   # other phrases are worked out from their words

    words, vecs = [], []
    with gzip.open(src, 'rt', encoding='utf8') as h:
        next(h)
        for line in h:
            k, _, rest = line.partition(' ')
            if keep(k): words.append(k); vecs.append(np.array(rest.split(), dtype=np.float32))
    order = sorted(range(len(words)), key=lambda i: (-freq(words[i]), words[i]))   # most common first: spelling fixes prefer common words
    words = [words[i] for i in order]; V = np.stack([vecs[i] for i in order])
    V /= np.linalg.norm(V, axis=1, keepdims=True) + 1e-9
    have = set(words)

    def sayable(w):   # words the computer may say: common, mostly-noun, singular, not a name
        if '_' in w or not w.isalpha() or len(w) < 3 or w in SKIP or w in STOP or freq(w) < 3.65: return False
        if w.endswith('ing') and w not in ING: return False
        ls = wn.lemmas(w)
        if not ls or w in first and freq(w) < 4.6: return False
        if wn.morphy(w, 'n') != w or (w.endswith('s') and not w.endswith('ss') and (w[:-1] in have or w[:-2] in have)): return False
        total = sum(l.count() + .3 for l in ls)
        return sum(l.count() + .3 for l in ls if l.synset().pos() == 'n' and l.name() == w) / total >= .55

    def bonus(w):   # added to the match score: well-known words and things you can picture come first
        n = [x for x in wn.synsets(w, 'n') if any(l.name() == w for l in x.lemmas())]
        return round(.3 * (min(freq(w), 5.2) - 4.5) + (.35 if n[0].lexname() in CONCRETE else 0), 2)

    say = [i for i, w in enumerate(words) if sayable(w)]
    _, _, P = np.linalg.svd(V[say], full_matrices=False)   # keep the directions that matter for the words it can say
    R = V @ P[:DIMS].T
    q = np.clip(np.round(R / (R.std(axis=1, keepdims=True) * 2.6) * 7), -7, 7).astype(int) + 8   # 4 bits a number, two to a byte
    packed = (q[:, ::2] << 4 | q[:, 1::2]).astype(np.uint8)
    os.makedirs(out, exist_ok=True)
    packed.tofile(os.path.join(out, 'same-page.bin'))
    json.dump({'dims': DIMS, 'words': ' '.join(words), 'say': say, 'bonus': [bonus(words[i]) for i in say]},
              open(os.path.join(out, 'same-page.json'), 'w'), separators=(',', ':'))
    print(len(words), 'words understood,', len(say), 'words it can say')
    return V, words, say


if __name__ == '__main__': main(*sys.argv[1:4])
