import re
import sqlite3
from datetime import datetime
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "dravidian_mt_v400.db"

TA_VOWELS = {
    "அ": "a", "ஆ": "ā", "இ": "i", "ஈ": "ī", "உ": "u", "ஊ": "ū",
    "எ": "e", "ஏ": "ē", "ஐ": "ai", "ஒ": "o", "ஓ": "ō", "ஔ": "au",
}
TA_MATRAS = {
    "ா": "ā", "ி": "i", "ீ": "ī", "ு": "u", "ூ": "ū",
    "ெ": "e", "ே": "ē", "ை": "ai", "ொ": "o", "ோ": "ō", "ௌ": "au",
}
TA_CONSONANTS = {
    "க": "k", "ங": "ṅ", "ச": "c", "ஞ": "ñ", "ட": "ṭ", "ண": "ṇ",
    "த": "t", "ந": "n", "ப": "p", "ம": "m", "ய": "y", "ர": "r",
    "ல": "l", "வ": "v", "ழ": "ḻ", "ள": "ḷ", "ற": "ṟ", "ன": "ṉ",
    "ஜ": "j", "ஷ": "ṣ", "ஸ": "s", "ஹ": "h",
}

def tamil_to_iso(text: str) -> str:
    out, i, n = [], 0, len(text)
    while i < n:
        ch = text[i]
        if ch in TA_CONSONANTS:
            base = TA_CONSONANTS[ch]
            nxt = text[i + 1] if i + 1 < n else ""
            if nxt == "்":
                out.append(base)
                i += 2
            elif nxt in TA_MATRAS:
                out.append(base + TA_MATRAS[nxt])
                i += 2
            else:
                out.append(base + "a")
                i += 1
        elif ch in TA_VOWELS:
            out.append(TA_VOWELS[ch])
            i += 1
        elif ch == "ஃ":
            out.append("ḵ")
            i += 1
        else:
            out.append(ch)
            i += 1
    return "".join(out).lower()

SCRIPT_TABLES = {
    "kn": {
        "v": {"a":"ಅ","ā":"ಆ","i":"ಇ","ī":"ಈ","u":"ಉ","ū":"ಊ","e":"ಎ","ē":"ಏ","ai":"ಐ","o":"ಒ","ō":"ಓ","au":"ಔ"},
        "m": {"a":"","ā":"ಾ","i":"ಿ","ī":"ೀ","u":"ು","ū":"ೂ","e":"ೆ","ē":"ೇ","ai":"ೈ","o":"ೊ","ō":"ೋ","au":"ೌ"},
        "c": {"k":"ಕ","kh":"ಖ","g":"ಗ","gh":"ಘ","ṅ":"ಙ","c":"ಚ","ch":"ಛ","j":"ಜ","jh":"ಝ","ñ":"ಞ",
              "ṭ":"ಟ","ṭh":"ಠ","ḍ":"ಡ","ḍh":"ಢ","ṇ":"ಣ","t":"ತ","th":"ಥ","d":"ದ","dh":"ಧ","n":"ನ",
              "p":"ಪ","ph":"ಫ","b":"ಬ","bh":"ಭ","m":"ಮ","y":"ಯ","r":"ರ","ṟ":"ಱ","l":"ಲ","ḷ":"ಳ","ḻ":"ೞ",
              "v":"ವ","ś":"ಶ","ṣ":"ಷ","s":"ಸ","h":"ಹ"},
        "virama": "್", "anusvara": "ಂ",
    },
    "te": {
        "v": {"a":"అ","ā":"ఆ","i":"ఇ","ī":"ఈ","u":"ఉ","ū":"ఊ","e":"ఎ","ē":"ఏ","ai":"ఐ","o":"ఒ","ō":"ఓ","au":"ఔ"},
        "m": {"a":"","ā":"ా","i":"ి","ī":"ీ","u":"ు","ū":"ూ","e":"ె","ē":"ే","ai":"ై","o":"ొ","ō":"ో","au":"ౌ"},
        "c": {"k":"క","kh":"ఖ","g":"గ","gh":"ఘ","ṅ":"ఙ","c":"చ","ch":"ఛ","j":"జ","jh":"ఝ","ñ":"ఞ",
              "ṭ":"ట","ṭh":"ఠ","ḍ":"డ","ḍh":"ఢ","ṇ":"ణ","t":"త","th":"థ","d":"ద","dh":"ధ","n":"న",
              "p":"ప","ph":"ఫ","b":"బ","bh":"భ","m":"మ","y":"య","r":"ర","ṟ":"ఱ","l":"ల","ḷ":"ళ","ḻ":"ఴ",
              "v":"వ","ś":"శ","ṣ":"ష","s":"స","h":"హ"},
        "virama": "్", "anusvara": "ం",
    },
    "ml": {
        "v": {"a":"അ","ā":"ആ","i":"ഇ","ī":"ഈ","u":"ഉ","ū":"ഊ","e":"എ","ē":"ഏ","ai":"ഐ","o":"ഒ","ō":"ഓ","au":"ഔ"},
        "m": {"a":"","ā":"ാ","i":"ി","ī":"ീ","u":"ു","ū":"ൂ","e":"െ","ē":"േ","ai":"ൈ","o":"ൊ","ō":"ോ","au":"ൌ"},
        "c": {"k":"ക","kh":"ഖ","g":"ഗ","gh":"ഘ","ṅ":"ങ","c":"ച","ch":"ഛ","j":"ജ","jh":"ഝ","ñ":"ഞ",
              "ṭ":"ട","ṭh":"ഠ","ḍ":"ഡ","ḍh":"ഢ","ṇ":"ണ","t":"ത","th":"ഥ","d":"ദ","dh":"ധ","n":"ന","ṉ":"ന",
              "p":"പ","ph":"ഫ","b":"ബ","bh":"ഭ","m":"മ","y":"യ","r":"ര","ṟ":"റ","l":"ല","ḷ":"ള","ḻ":"ഴ",
              "v":"വ","ś":"ശ","ṣ":"ഷ","s":"സ","h":"ഹ"},
        "virama": "്", "anusvara": "ം",
    },
    "hi": {
        "v": {"a":"अ","ā":"आ","i":"इ","ī":"ई","u":"उ","ū":"ऊ","e":"ए","ē":"ए","ai":"ऐ","o":"ओ","ō":"ओ","au":"औ"},
        "m": {"a":"","ā":"ा","i":"ि","ī":"ी","u":"ु","ū":"ू","e":"े","ē":"े","ai":"ै","o":"ो","ō":"ो","au":"ौ"},
        "c": {"k":"क","kh":"ख","g":"ग","gh":"घ","ṅ":"ङ","c":"च","ch":"छ","j":"ज","jh":"झ","ñ":"ञ",
              "ṭ":"ट","ṭh":"ठ","ḍ":"ड","ḍh":"ढ","ṛ":"ड़","ṛh":"ढ़","ṇ":"ण","t":"त","th":"थ","d":"द","dh":"ध","n":"न",
              "p":"प","ph":"फ","b":"ब","bh":"भ","m":"म","y":"य","r":"र","l":"ल","ḷ":"ळ",
              "v":"व","ś":"श","ṣ":"ष","s":"स","h":"ह"},
        "virama": "्", "anusvara": "ं",
    },
}

VOWEL_KEYS = ["ai", "au", "ā", "ī", "ū", "ē", "ō", "a", "i", "u", "e", "o"]

def iso_to_native(iso_text: str, lang: str) -> str:
    if lang == "en" or lang not in SCRIPT_TABLES:
        return iso_text
    tbl = SCRIPT_TABLES[lang]
    cons_keys = sorted(tbl["c"].keys(), key=len, reverse=True)
    words_out = []
    for word in iso_text.split():
        res, i, n = [], 0, len(word)
        while i < n:
            if word[i] in ("ṁ", "ṃ"):
                res.append(tbl["anusvara"])
                i += 1
                continue
            if word[i] == "ŭ" and lang == "ml":
                res.append("ു്")
                i += 1
                continue
            mc = next((ck for ck in cons_keys if word.startswith(ck, i)), None)
            if mc:
                i += len(mc)
                mv = next((vk for vk in VOWEL_KEYS if word.startswith(vk, i)), None)
                if mv:
                    res.append(tbl["c"][mc] + tbl["m"][mv])
                    i += len(mv)
                else:
                    res.append(tbl["c"][mc] + tbl["virama"])
                continue
            mv = next((vk for vk in VOWEL_KEYS if word.startswith(vk, i)), None)
            if mv:
                res.append(tbl["v"][mv])
                i += len(mv)
                continue
            res.append(word[i])
            i += 1
        w_str = "".join(res)
        if lang == "kn":
            w_str = w_str.replace("ನ್ದ", "ಂದ").replace("ಣ್ಣ್ಗ", "ಣ್ಣುಗ")
        elif lang == "te":
            w_str = w_str.replace("ణ్డి", "ండి").replace("న్ద", "ంద")
        elif lang == "ml":
            for old, new in ((r"മ്$", "ം"), (r"ള്$", "ൾ"), (r"ന്$", "ൻ"), (r"ര്$", "ർ"), (r"ല്$", "ൽ")):
                w_str = re.sub(old, new, w_str)
            w_str = (
                w_str.replace("ോട്ു്", "ോട്").replace("ടു്", "ട്").replace("ണ്ട്ു്", "ണ്ട്")
                .replace("ക്ക്ു്", "ക്ക്").replace("നിന്ന്ു്", "നിന്ന്").replace("പഴംകൾ", "പഴങ്ങൾ").replace("ര്ക്ക്", "ർക്ക്").replace("ര്ഷ", "ർഷ")
            )
        elif lang == "hi":
            w_str = re.sub(r"्$", "", w_str)
        words_out.append(w_str)
    return " ".join(words_out)

AUX_PNG_MAP = {
    "koṇṭirukkiṟāṉ": "CONT_PRS_3SG_M", "koṇṭirukkiṟāḷ": "CONT_PRS_3SG_F",
    "koṇṭirukkiṟār": "CONT_PRS_3SG_HON", "koṇṭirukkiṟārkaḷ": "CONT_PRS_3PL_H",
    "koṇṭirukkiṟatu": "CONT_PRS_3SG_N", "koṇṭirukkiṉṟaṉa": "CONT_PRS_3PL_N",
    "koṇṭiruntāṉ": "CONT_PST_3SG_M", "koṇṭiruntāḷ": "CONT_PST_3SG_F",
    "koṇṭiruntār": "CONT_PST_3SG_HON", "koṇṭiruntārkaḷ": "CONT_PST_3PL_H",
    "koṇṭiruntatu": "CONT_PST_3SG_N", "koṇṭiruntaṉa": "CONT_PST_3PL_N",
}

def split_tamil_sentences(passage: str) -> list[str]:
    normalized = re.sub(r"([.!?।])(?=[஀-௿a-zA-Z])", r" ", passage.strip())
    return [p.strip() for p in re.split(r"(?<=[.!?।])\s+", normalized) if p.strip()]

class TolkappiyamSentenceTranslator:
    def __init__(self, db_path: str | Path = DEFAULT_DB_PATH):
        self.db_path = str(db_path)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row

    def resolve_vbp(self, vbp_iso: str) -> str | None:
        hit = self.conn.execute(
            "SELECT lemma FROM tamil_surface_index WHERE surface_iso = ? AND tag = 'VBP'", (vbp_iso,)
        ).fetchone()
        if hit:
            return hit[0]
        cands = []
        if vbp_iso.endswith("ntu") or vbp_iso.endswith("ttu"):
            cands.append(vbp_iso[:-3])
        elif vbp_iso.endswith("i"):
            cands.extend([vbp_iso[:-1] + "u", vbp_iso[:-1]])
        for c in cands:
            r = self.conn.execute("SELECT lemma FROM tamil_lexicon WHERE lemma = ? OR stem = ?", (c, c)).fetchone()
            if r:
                return r[0]
        return None

    def lookup_surface(self, iso_phrase: str) -> dict | None:
        m = re.match(r"^(.+?)(?:\s+|k)(koṇṭirukki[ṟṉ]a?[a-zāīūēōṟṉḷḻṇṭ]*|koṇṭirunt[a-zāīūēōṟṉḷḻṇṭ]*)$", iso_phrase)
        if m:
            tag = AUX_PNG_MAP.get(m.group(2).strip())
            if tag:
                lem = self.resolve_vbp(m.group(1).strip())
                if lem:
                    return {"surface_iso": iso_phrase, "lemma": lem, "paradigm": "V_PROG_GEN", "pos": "V", "tag": tag, "match_mode": "V_PROG_GEN"}
        row = self.conn.execute(
            "SELECT surface_iso, lemma, paradigm, pos, tag FROM tamil_surface_index WHERE surface_iso = ?", (iso_phrase,)
        ).fetchone()
        if row:
            d = dict(row)
            d["match_mode"] = "FST_EXACT"
            return d
        stripped = re.sub(r"([aāiīuūeēoō])([ptkc])$", r"\1", iso_phrase)
        if stripped != iso_phrase:
            row2 = self.conn.execute(
                "SELECT surface_iso, lemma, paradigm, pos, tag FROM tamil_surface_index WHERE surface_iso = ?", (stripped,)
            ).fetchone()
            if row2:
                d = dict(row2)
                d["match_mode"] = "SANDHI_CLIP"
                return d
        return None

    def synthesize_slot(self, src_lemma: str, tag: str, target_lang: str) -> str:
        lex = self.conn.execute(
            "SELECT tgt_lemma, tgt_stem, tgt_obl, paradigm FROM bilingual_lexicon WHERE src_lemma = ? AND target_lang = ?",
            (src_lemma, target_lang),
        ).fetchone()
        if not lex:
            return f"[{src_lemma}:{tag}]"
        par_id = "V_PROG_GEN" if tag.startswith("CONT_") else lex["paradigm"]
        par = self.conn.execute(
            "SELECT template FROM target_paradigms WHERE target_lang = ? AND paradigm = ? AND tag = ?",
            (target_lang, par_id, tag),
        ).fetchone()
        if not par:
            par = self.conn.execute(
                "SELECT template FROM target_paradigms WHERE target_lang = ? AND paradigm = ? AND tag = ?",
                (target_lang, lex["paradigm"], tag),
            ).fetchone()
        if not par:
            return lex["tgt_lemma"]
        stem = (lex["tgt_stem"] or lex["tgt_lemma"] or "").strip()
        if tag.startswith("CONT_") and target_lang == "hi" and stem.endswith("nā"):
            stem = stem[:-2]
        elif tag.startswith("CONT_") and target_lang == "ml" and stem.endswith("uka"):
            stem = stem[:-3]
        return (
            par["template"]
            .replace("{lemma}", lex["tgt_lemma"] or "")
            .replace("{stem}", stem)
            .replace("{obl}", lex["tgt_obl"] or "")
        )

    def _synthesize_en_clause(self, c_slots: list[dict]) -> str:
        if not c_slots:
            return ""
        if any(s["tag"] == "MOD_NEC_Q" for s in c_slots):
            pieces = [s["lemma"] if s["tag"] == "RAW" else self.synthesize_slot(s["lemma"], s["tag"], "en") for s in c_slots]
            conj = [pieces[idx] + "," for idx, s in enumerate(c_slots) if s["tag"] == "COND_DISC"]
            mod = [pieces[idx] for idx, s in enumerate(c_slots) if s["tag"] == "MOD_NEC_Q"]
            dat = [pieces[idx].replace("to ", "") for idx, s in enumerate(c_slots) if s["tag"] == "PL_DAT_INCL"]
            inf = [pieces[idx].replace("to ", "") for idx, s in enumerate(c_slots) if s["tag"] == "INF"]
            obj = [pieces[idx] for idx, s in enumerate(c_slots) if s["tag"].endswith("NOM")]
            adv = [pieces[idx] for idx, s in enumerate(c_slots) if s["tag"].startswith("ADV")]
            used = {idx for idx, s in enumerate(c_slots) if s["tag"] in ("COND_DISC", "MOD_NEC_Q", "PL_DAT_INCL", "INF", "ADV_MNR") or s["tag"].endswith("NOM")}
            rest = [p for idx, p in enumerate(pieces) if idx not in used]
            return " ".join(conj + mod + dat + inf + obj + adv + rest)

        # 1. Group Tamil postpositions (POST_TEMP like 'after', 'on') before their preceding NP
        grouped = []
        i = 0
        while i < len(c_slots):
            s = c_slots[i]
            val = s["lemma"] if s["tag"] == "RAW" else self.synthesize_slot(s["lemma"], s["tag"], "en")
            if s["pos"] == "POST" and grouped:
                # Pull preceding NP modifier chain (up to 3 preceding non-verb tokens) after the preposition
                np_chunk = []
                while grouped and grouped[-1]["pos"] not in ("V", "POST", "PUNCT") and len(np_chunk) < 3:
                    np_chunk.insert(0, grouped.pop())
                np_text = " ".join(x["text"] for x in np_chunk)
                # Strip redundant 'for the ' if followed by 'after'
                if val == "after" and np_text.startswith("for the "):
                    np_text = "a " + np_text[8:]
                grouped.append({"text": f"{val} {np_text}".strip(), "pos": "PP", "tag": "PP"})
            else:
                grouped.append({"text": val, "pos": s["pos"], "tag": s["tag"]})
            i += 1

        # 2. If clause ends with a bare nominal predicate after a PP (e.g., [after a cool env] + [change]), front the head noun
        if len(grouped) >= 2 and grouped[-1]["pos"] == "N" and grouped[-2]["pos"] == "PP":
            head_n = grouped.pop()
            grouped.insert(0, head_n)

        # 3. Local SVO inside this clause: attach finite verb directly after its local subject noun
        verb_idxs = [idx for idx, g in enumerate(grouped) if g["pos"] == "V"]
        if verb_idxs:
            v_idx = verb_idxs[-1]
            subjs = [idx for idx in range(v_idx) if grouped[idx]["pos"] == "N"]
            s_idx = subjs[-1] if subjs else -1
            if 0 <= s_idx < v_idx:
                prefix = [g["text"] for g in grouped[:s_idx]]
                if prefix:
                    prefix[-1] = prefix[-1] + ","
                subj = grouped[s_idx]["text"]
                verb = grouped[v_idx]["text"]
                mid = [grouped[k]["text"] for k in range(s_idx + 1, v_idx)]
                suffix = [g["text"] for g in grouped[v_idx + 1:]]
                return " ".join(prefix + [subj, verb] + mid + suffix)

        return " ".join(g["text"] for g in grouped)

    def translate_sentence(self, tamil_sentence: str) -> dict:
        is_question = tamil_sentence.strip().endswith("?")
        # Tokenize keeping ':' and ';' as explicit clause boundary tokens
        spaced = re.sub(r"([:;])", r" \1 ", re.sub(r"[.!?।,]+$", "", tamil_sentence.strip()))
        raw_tokens = [t for t in spaced.split() if t]
        iso_tokens = [t if t in (":", ";") else tamil_to_iso(t) for t in raw_tokens]

        slots, oov, i = [], [], 0
        while i < len(iso_tokens):
            if iso_tokens[i] in (":", ";"):
                slots.append({"raw_ta": raw_tokens[i], "surface_iso": iso_tokens[i], "lemma": iso_tokens[i], "paradigm": "PUNCT", "pos": "PUNCT", "tag": "PUNCT", "match_mode": "PUNCT"})
                i += 1
                continue
            matched = False
            for span in (3, 2, 1):
                if i + span <= len(iso_tokens) and not any(x in (":", ";") for x in iso_tokens[i : i + span]):
                    cand = " ".join(iso_tokens[i : i + span])
                    hit = self.lookup_surface(cand)
                    if hit:
                        hit["raw_ta"] = " ".join(raw_tokens[i : i + span])
                        slots.append(hit)
                        i += span
                        matched = True
                        break
            if not matched:
                oov.append(f"{raw_tokens[i]} ({iso_tokens[i]})")
                slots.append({"raw_ta": raw_tokens[i], "surface_iso": iso_tokens[i], "lemma": iso_tokens[i], "paradigm": "-", "tag": "RAW", "pos": "UNK", "match_mode": "OOV"})
                i += 1

        outputs = {"slots": [s for s in slots if s["pos"] != "PUNCT"], "oov_tokens": oov}
        for lang in ("kn", "te", "ml", "hi", "en"):
            if lang == "en":
                # Split into clauses on ':' and ';' and synthesize each clause independently
                clauses, curr = [], []
                for s in slots:
                    if s["pos"] == "PUNCT":
                        clauses.append((curr, s["lemma"]))
                        curr = []
                    else:
                        curr.append(s)
                clauses.append((curr, ""))
                en_parts = []
                for c_slots, sep in clauses:
                    c_str = self._synthesize_en_clause(c_slots)
                    if c_str:
                        en_parts.append(c_str + sep)
                iso_sent = " ".join(en_parts)
                if iso_sent:
                    iso_sent = iso_sent[0].upper() + iso_sent[1:]
            else:
                pieces = []
                for s in slots:
                    if s["pos"] == "PUNCT":
                        if pieces:
                            pieces[-1] = pieces[-1] + s["lemma"]
                    elif s["tag"] == "RAW":
                        pieces.append(s["lemma"])
                    else:
                        pieces.append(self.synthesize_slot(s["lemma"], s["tag"], lang))
                iso_sent = " ".join(pieces)

            native_sent = iso_sent if lang == "en" else iso_to_native(iso_sent, lang)
            punct = "?" if is_question else ("।" if lang == "hi" else ".")
            outputs[lang] = {"iso": iso_sent + punct, "native": native_sent + punct}
        return outputs


def translate_tamil_passage(passage: str, db_path: Path = DEFAULT_DB_PATH) -> None:
    print("=" * 84)
    print("TOLKĀPPIYAM SLOT-MATRIX PAN-DRAVIDIAN + HINDI + ENGLISH MT (Release v400.3)")
    print(f"Execution Timestamp : {datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')}")
    print("=" * 84)
    translator = TolkappiyamSentenceTranslator(db_path)
    for idx, sent in enumerate(split_tamil_sentences(passage), start=1):
        print()
        print(f"[Sentence {idx}] Tamil (ta): {sent}")
        print("-" * 84)
        res = translator.translate_sentence(sent)
        for code, label in [("kn", "Kannada (kn)  "), ("te", "Telugu (te)   "), ("ml", "Malayalam (ml)"), ("hi", "Hindi (hi)    "), ("en", "English (en)  ")]:
            print(f"  {label}: {res[code]['native']}")
        if res["oov_tokens"]:
            print(f"  [!] OOV tokens: {', '.join(res['oov_tokens'])}")

if __name__ == "__main__":
    sample = (
        "மரங்களிலிருந்து பழங்கள் விழுந்து கொண்டிருக்கின்றன. "
        "இலக்குவன் இராமனோடு கூட காட்டுக்குப் போனான். "
        "அப்படியானால் எல்லாருக்கும் இராமாயணம் நன்றாகத் தெரிய வேண்டுமா?"
    )
    translate_tamil_passage(sample)
