import sqlite3
from pathlib import Path
import pandas as pd
import streamlit as st
from translate_passages_v400_3 import (
    TolkappiyamSentenceTranslator,
    iso_to_native,
    split_tamil_sentences,
    tamil_to_iso,
)

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB = BASE_DIR / "dravidian_mt_v400.db"

st.set_page_config(
    page_title="Tolkāppiyam Pan-Dravidian + Hindi + English MT (v400.3)",
    page_icon="🌿",
    layout="wide",
)

REV_MAPS = {
    "kn": {
        "v": {"ಅ":"a","ಆ":"ā","ಇ":"i","ಈ":"ī","ಉ":"u","ಊ":"ū","ಎ":"e","ಏ":"ē","ಐ":"ai","ಒ":"o","ಓ":"ō","ಔ":"au"},
        "m": {"ಾ":"ā","ಿ":"i","ೀ":"ī","ು":"u","ೂ":"ū","ೆ":"e","ೇ":"ē","ೈ":"ai","ೊ":"o","ೋ":"ō","ೌ":"au"},
        "c": {"ಕ":"k","ಖ":"kh","ಗ":"g","ಘ":"gh","ಙ":"ṅ","ಚ":"c","ಛ":"ch","ಜ":"j","ಝ":"jh","ಞ":"ñ",
              "ಟ":"ṭ","ಠ":"ṭh","ಡ":"ḍ","ಢ":"ḍh","ಣ":"ṇ","ತ":"t","ಥ":"th","ದ":"d","ಧ":"dh","ನ":"n",
              "ಪ":"p","ಫ":"ph","ಬ":"b","ಭ":"bh","ಮ":"m","ಯ":"y","ರ":"r","ಱ":"ṟ","ಲ":"l","ಳ":"ḷ","ೞ":"ḻ",
              "ವ":"v","ಶ":"ś","ಷ":"ṣ","ಸ":"s","ಹ":"h"},
        "virama": "್", "anusvara": "ṁ", "drop_final_a": False,
    },
    "te": {
        "v": {"అ":"a","ఆ":"ā","ఇ":"i","ఈ":"ī","ఉ":"u","ఊ":"ū","ఎ":"e","ఏ":"ē","ఐ":"ai","ఒ":"o","ఓ":"ō","ఔ":"au"},
        "m": {"ా":"ā","ి":"i","ీ":"ī","ు":"u","ూ":"ū","ె":"e","ే":"ē","ై":"ai","ొ":"o","ో":"ō","ౌ":"au"},
        "c": {"క":"k","ఖ":"kh","గ":"g","ఘ":"gh","ఙ":"ṅ","చ":"c","ఛ":"ch","జ":"j","ఝ":"jh","ఞ":"ñ",
              "ట":"ṭ","ఠ":"ṭh","డ":"ḍ","ఢ":"ḍh","ణ":"ṇ","త":"t","థ":"th","d":"ద","dh":"ధ","n":"న",
              "ప":"p","ఫ":"ph","బ":"b","భ":"bh","మ":"m","y":"య","ర":"r","ఱ":"ṟ","ల":"l","ళ":"ḷ","ఴ":"ḻ",
              "వ":"v","శ":"ś","ష":"ṣ","స":"s","h":"హ"},
        "virama": "్", "anusvara": "ṁ", "drop_final_a": False,
    },
    "ml": {
        "v": {"അ":"a","ആ":"ā","ഇ":"i","ഈ":"ī","ഉ":"u","ഊ":"ū","എ":"e","ഏ":"ē","ഐ":"ai","ഒ":"o","ഓ":"ō","ഔ":"au"},
        "m": {"ാ":"ā","ി":"i","ീ":"ī","ു":"u","ൂ":"ū","െ":"e","േ":"ē","ൈ":"ai","ൊ":"o","ോ":"ō","ൌ":"au"},
        "c": {"ക":"k","ഖ":"kh","ഗ":"g","ഘ":"gh","ങ":"ṅ","ച":"c","ഛ":"ch","ജ":"j","ഝ":"jh","ഞ":"ñ",
              "ട":"ṭ","ഠ":"ṭh","ഡ":"ഡ","ഢ":"ḍh","ണ":"ṇ","ത":"t","ഥ":"th","ദ":"d","ധ":"dh","ന":"n",
              "പ":"p","ഫ":"ph","ബ":"b","ഭ":"bh","മ":"m","യ":"y","ര":"r","റ":"ṟ","ല":"l","ള":"ḷ","ഴ":"ḻ",
              "വ":"v","ശ":"ś","ഷ":"ṣ","സ":"s","ഹ":"h"},
        "chillu": {"ം":"m","ൾ":"ḷ","ൻ":"n","ർ":"r","ൽ":"l"},
        "virama": "്", "anusvara": "ṁ", "drop_final_a": False,
    },
    "hi": {
        "v": {"अ":"a","आ":"ā","इ":"i","ई":"ī","उ":"u","ऊ":"ū","ए":"e","ऐ":"ai","ओ":"o","औ":"au"},
        "m": {"ा":"ā","ि":"i","ी":"ī","ु":"u","ू":"ū","े":"e","ै":"ai","ो":"o","ौ":"au"},
        "c": {"क":"k","ख":"kh","ग":"g","घ":"gh","ङ":"ṅ","च":"c","छ":"ch","ज":"j","झ":"jh","ञ":"ñ",
              "ट":"ṭ","ठ":"ṭh","ड":"ḍ","ढ":"ḍh","ड़":"ṛ","ढ़":"ṛh","ण":"ṇ","त":"t","थ":"th","द":"d","ध":"dh","न":"n",
              "प":"p","फ":"ph","ब":"b","भ":"bh","म":"m","य":"y","र":"r","ल":"l","ळ":"ḷ",
              "व":"v","श":"ś","ष":"ṣ","स":"s","ह":"h"},
        "virama": "्", "anusvara": "ṁ", "drop_final_a": True,
    },
}

def native_to_iso(text: str, lang: str) -> str:
    if lang == "en" or lang not in REV_MAPS:
        return text.strip().lower()
    cfg = REV_MAPS[lang]
    words_out = []
    for word in text.strip().split():
        res, i, n = [], 0, len(word)
        while i < n:
            ch = word[i]
            if lang == "ml" and ch in cfg.get("chillu", {}):
                res.append(cfg["chillu"][ch])
                i += 1
                continue
            if ch in (cfg["anusvara"], "ಂ", "ం", "ം", "ं"):
                res.append("ṁ")
                i += 1
                continue
            if ch in cfg["c"]:
                base = cfg["c"][ch]
                nxt = word[i + 1] if i + 1 < n else ""
                if nxt == cfg["virama"]:
                    res.append(base)
                    i += 2
                elif nxt in cfg["m"]:
                    res.append(base + cfg["m"][nxt])
                    i += 2
                else:
                    res.append(base if (cfg["drop_final_a"] and i == n - 1 and len(res) > 0) else base + "a")
                    i += 1
            elif ch in cfg["v"]:
                res.append(cfg["v"][ch])
                i += 1
            elif ch == "़":
                i += 1
            else:
                res.append(ch)
                i += 1
        words_out.append("".join(res))
    return " ".join(words_out).lower()

def auto_fetch_5langs(raw_word: str) -> tuple[dict, str]:
    w = raw_word.strip()
    is_tamil = any("஀" <= ch <= "௿" for ch in w)
    src_lang = "ta" if is_tamil else "en"
    fetched = {"ta": w, "err": ""}
    try:
        from deep_translator import GoogleTranslator, MyMemoryTranslator
        def _tr(text_in: str, s_l: str, t_l: str) -> str:
            try:
                res = GoogleTranslator(source=s_l, target=t_l).translate(text_in)
                if res and res.strip().lower() != text_in.strip().lower():
                    return res.strip()
            except Exception:
                pass
            mm_map = {"ta": "ta-IN", "kn": "kn-IN", "te": "te-IN", "ml": "ml-IN", "hi": "hi-IN", "en": "en-GB"}
            res2 = MyMemoryTranslator(source=mm_map[s_l], target=mm_map[t_l]).translate(text_in)
            return (res2 or "").strip()

        if not is_tamil:
            fetched["ta"] = _tr(w, "en", "ta") or w
            fetched["en"] = w.lower()
        for lang in ("kn", "te", "ml", "hi", "en"):
            if lang == "en" and not is_tamil:
                continue
            tr_val = _tr(w, src_lang, lang)
            if not tr_val or tr_val.lower() == w.lower():
                raise RuntimeError(f"Unchanged translation for '{lang}'")
            fetched[lang] = tr_val.lower() if lang == "en" else native_to_iso(tr_val, lang)
    except Exception as ex:
        for k in ("kn", "te", "ml", "hi", "en"):
            fetched[k] = ""
        fetched["err"] = f"Online lookup unavailable ({ex}). Enter the 5 target stems manually."
    return fetched, fetched["ta"]

def register_new_lexeme(
    db_path: Path, ta_word: str, pos_filter: str,
    kn_iso: str, te_iso: str, ml_iso: str, hi_iso: str, en_word: str
) -> tuple[str, int]:
    iso_lem = tamil_to_iso(ta_word.strip())
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    rules = cur.execute(
        "SELECT * FROM paradigm_inference_rules WHERE pos_filter = ? ORDER BY priority ASC", (pos_filter,)
    ).fetchall()

    inf = None
    for r in rules:
        suf = r["iso_suffix"] or ""
        if iso_lem.endswith(suf):
            base = iso_lem[:-r["strip_len"]] if r["strip_len"] > 0 else iso_lem
            inf = {
                "lemma": iso_lem, "stem": base + (r["stem_add"] or ""), "obl": base + (r["obl_add"] or ""),
                "ta_para": r["ta_paradigm"], "kn_para": r["kn_para"], "te_para": r["te_para"],
                "ml_para": r["ml_para"], "en_para": r["en_para"],
            }
            break

    if not inf:
        inf = {
            "lemma": iso_lem, "stem": iso_lem, "obl": iso_lem,
            "ta_para": "INDECL", "kn_para": "DIRECT_KN", "te_para": "DIRECT_TE",
            "ml_para": "DIRECT_ML", "en_para": "DIRECT_EN",
        }

    cur.execute(
        "INSERT OR REPLACE INTO tamil_lexicon (lemma, stem, obl, paradigm) VALUES (?, ?, ?, ?)",
        (inf["lemma"], inf["stem"], inf["obl"], inf["ta_para"]),
    )

    hi_para = "HI_V_REG" if pos_filter == "verb" else "HI_N_M_CONS"
    for b in [
        (iso_lem, "kn", kn_iso.strip(), kn_iso.strip(), kn_iso.strip(), inf["kn_para"]),
        (iso_lem, "te", te_iso.strip(), te_iso.strip(), te_iso.strip(), inf["te_para"]),
        (iso_lem, "ml", ml_iso.strip(), ml_iso.strip(), ml_iso.strip(), inf["ml_para"]),
        (iso_lem, "en", en_word.strip(), en_word.strip(), en_word.strip(), inf["en_para"]),
        (iso_lem, "hi", hi_iso.strip(), hi_iso.strip(), hi_iso.strip(), hi_para),
    ]:
        cur.execute(
            "INSERT OR REPLACE INTO bilingual_lexicon (src_lemma, target_lang, tgt_lemma, tgt_stem, tgt_obl, paradigm) VALUES (?, ?, ?, ?, ?, ?)", b
        )

    pos_tag = "V" if pos_filter == "verb" else "N"
    cur.execute(
        "INSERT OR IGNORE INTO tamil_surface_index (surface_iso, lemma, paradigm, pos, tag) VALUES (?, ?, ?, ?, ?)",
        (iso_lem, inf["lemma"], inf["ta_para"], pos_tag, "SG_NOM"),
    )
    surf_added = cur.rowcount

    t_pars = cur.execute("SELECT pos, tag, template FROM tamil_paradigms WHERE paradigm = ?", (inf["ta_para"],)).fetchall()
    for tp in t_pars:
        surf = tp["template"].replace("{lemma}", inf["lemma"]).replace("{stem}", inf["stem"]).replace("{obl}", inf["obl"])
        cur.execute(
            "INSERT OR IGNORE INTO tamil_surface_index (surface_iso, lemma, paradigm, pos, tag) VALUES (?, ?, ?, ?, ?)",
            (surf, inf["lemma"], inf["ta_para"], tp["pos"], tp["tag"]),
        )
        surf_added += cur.rowcount

    conn.commit()
    conn.close()
    return iso_lem, surf_added

st.markdown("""
<style>
  html, body, [class*="css"] {
      font-family: 'Nirmala UI', 'Segoe UI', sans-serif;
      -webkit-font-smoothing: antialiased;
      text-rendering: optimizeLegibility;
  }
  .tol-sent-hdr {
      font-size: 14.5px; font-weight: 600; color: #7F1D1D;
      background-color: #FEF2F2; border-left: 4px solid #7F1D1D;
      padding: 6px 10px; margin: 8px 0 10px 0; line-height: 1.45;
  }
  .tol-lang-lbl {
      font-size: 11px; font-weight: 700; color: #334155;
      margin-bottom: 3px; text-transform: uppercase; letter-spacing: 0.3px;
  }
  .tol-card {
      font-family: 'Nirmala UI', sans-serif; font-size: 13.5px; font-weight: 500;
      color: #0F172A; background-color: #F8FAFC; border: 1px solid #CBD5E1;
      border-radius: 5px; padding: 8px 10px; line-height: 1.55; min-height: 68px;
  }
  .tol-iso { font-size: 11px; color: #475569; margin-top: 4px; line-height: 1.35; }
</style>
""", unsafe_allow_html=True)

st.title("Tolkāppiyam Slot-Matrix Pan-Dravidian + Hindi + English MT")
st.caption("Release v400.3 · O(1) Materialized FST + V_PROG_GEN Progressive Aspect + ISO 15919 Pivot")

@st.cache_resource
def get_translator(db_file: str) -> TolkappiyamSentenceTranslator:
    return TolkappiyamSentenceTranslator(db_file)

with st.sidebar:
    st.header("Lexicon & Controls")
    db_path = DEFAULT_DB
    if db_path.exists():
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        lex_cnt = conn.execute("SELECT COUNT(*) FROM tamil_lexicon").fetchone()[0]
        surf_cnt = conn.execute("SELECT COUNT(*) FROM tamil_surface_index").fetchone()[0]
        par_cnt = conn.execute("SELECT COUNT(*) FROM target_paradigms").fetchone()[0]
        conn.close()
        st.success(f"Connected: {db_path.name}")
        c1, c2, c3 = st.columns(3)
        c1.metric("Lemmas", lex_cnt)
        c2.metric("Surfaces", f"{surf_cnt:,}")
        c3.metric("Rules", par_cnt)
    else:
        st.error(f"Database missing at: {db_path}")
        st.stop()

    st.divider()
    enable_online_oov = st.toggle("Enable Online OOV Auto-Lookup", value=False)

    if enable_online_oov:
        with st.expander("➕ Register New Tamil Word", expanded=True):
            new_pos = st.selectbox("Part of Speech", ["noun", "verb"], key="reg_pos")
            new_ta = st.text_input("Tamil Root Word (தமிழ்)", key="reg_ta", placeholder="e.g., புத்தகம்")
            if st.button("🔍 Auto-Translate 5 Languages", use_container_width=True):
                if new_ta.strip():
                    tr_map, ta_w = auto_fetch_5langs(new_ta)
                    if tr_map.get("err"):
                        st.error(tr_map["err"])
                    else:
                        st.session_state["reg_ta"] = ta_w
                        for k in ("kn", "te", "ml", "hi", "en"):
                            st.session_state[f"reg_{k}"] = tr_map[k]
                else:
                    st.warning("Enter a Tamil word first.")

            new_kn = st.text_input("Kannada (ISO 15919)", key="reg_kn")
            new_te = st.text_input("Telugu (ISO 15919)", key="reg_te")
            new_ml = st.text_input("Malayalam (ISO 15919)", key="reg_ml")
            new_hi = st.text_input("Hindi (ISO 15919)", key="reg_hi")
            new_en = st.text_input("English Lemma", key="reg_en")

            if st.button("💾 Save & Materialize", type="primary", use_container_width=True):
                if all([new_ta.strip(), new_kn.strip(), new_te.strip(), new_ml.strip(), new_hi.strip(), new_en.strip()]):
                    iso_added, cnt = register_new_lexeme(db_path, new_ta, new_pos, new_kn, new_te, new_ml, new_hi, new_en)
                    get_translator.clear()
                    st.success(f"Saved '{new_ta}' ({iso_added}) + {cnt} forms!")
                    st.rerun()
                else:
                    st.warning("Fill in all 5 target fields before saving.")

    st.divider()
    st.subheader("Verified Benchmark Passages")
    presets = {
        "1. Full Multi-Sentence Benchmark": (
            "பசுமையாக வளைந்து செல்லும் பாதைகளின் இருபுறங்களிலும் தோட்டங்கள் காட்சி அளிக்கின்றன. "
            "மரங்களிலிருந்து பழங்கள் விழுந்து கொண்டிருக்கின்றன. "
            "இலக்குவன் இராமனோடு கூட காட்டுக்குப் போனான். "
            "அப்படியானால் எல்லாருக்கும் இராமாயணம் நன்றாகத் தெரிய வேண்டுமா?"
        ),
        "2. Mumbai Weather Bulletin": "மும்பை வானிலை நிலவரம்: சற்று குளிர்ச்சியான சூழலுக்குப் பிறகு மாற்றம்; புத்தாண்டு அன்று மீண்டும் வெப்பம் அதிகரிக்கும்.",
        "3. Nature & Landscape": "பசுமையாக வளைந்து செல்லும் பாதைகளின் இருபுறங்களிலும் தோட்டங்கள் காட்சி அளிக்கின்றன.",
        "4. Progressive Action": "மரங்களிலிருந்து பழங்கள் விழுந்து கொண்டிருக்கின்றன.",
        "5. Interrogative Modal": "அப்படியானால் எல்லாருக்கும் இராமாயணம் நன்றாகத் தெரிய வேண்டுமா?",
    }
    chosen = st.selectbox("Select preset:", list(presets.keys()))
    if st.button("Load Preset", use_container_width=True):
        st.session_state["tamil_input"] = presets[chosen]

if "tamil_input" not in st.session_state:
    st.session_state["tamil_input"] = presets["1. Full Multi-Sentence Benchmark"]

tamil_text = st.text_area("Enter Tamil Sentence or Passage:", key="tamil_input", height=115)
c_opt1, c_opt2 = st.columns(2)
show_iso = c_opt1.checkbox("Show ISO 15919 Transliteration", value=True)
show_slots = c_opt2.checkbox("Show Tolkāppiyam Slot-Matrix Table", value=True)

if st.button("Translate Across All 5 Languages", type="primary"):
    st.session_state["is_translated"] = True

if st.session_state.get("is_translated", False):
    translator = get_translator(str(db_path))
    sentences = split_tamil_sentences(tamil_text)
    if not sentences:
        st.warning("Please enter at least one Tamil sentence.")
    for idx, sent in enumerate(sentences, start=1):
        st.markdown(f'<div class="tol-sent-hdr">Sentence {idx}: {sent}</div>', unsafe_allow_html=True)
        res = translator.translate_sentence(sent)

        cols = st.columns(5)
        for col, (code, label) in zip(cols, [("kn", "Kannada (kn)"), ("te", "Telugu (te)"), ("ml", "Malayalam (ml)"), ("hi", "Hindi (hi)"), ("en", "English (en)")]):
            with col:
                iso_html = f'<div class="tol-iso">{res[code]["iso"]}</div>' if (show_iso and code != "en") else ""
                st.markdown(
                    f'<div class="tol-lang-lbl">{label}</div>'
                    f'<div class="tol-card">{res[code]["native"]}{iso_html}</div>',
                    unsafe_allow_html=True,
                )

        if res["oov_tokens"]:
            st.warning(f"Unindexed OOV tokens: {', '.join(res['oov_tokens'])}")
            if enable_online_oov and st.button(f"⚡ Auto-Translate & Register OOVs (Sentence {idx})", key=f"oov_btn_{idx}"):
                for raw_oov in [s["raw_ta"] for s in res["slots"] if s["match_mode"] == "OOV"]:
                    tr_map, ta_w = auto_fetch_5langs(raw_oov)
                    if not tr_map.get("err") and all(tr_map.get(k) for k in ("kn", "te", "ml", "hi", "en")):
                        register_new_lexeme(db_path, ta_w, "noun", tr_map["kn"], tr_map["te"], tr_map["ml"], tr_map["hi"], tr_map["en"])
                get_translator.clear()
                st.rerun()

        if show_slots:
            enriched_rows = []
            for s in res["slots"]:
                row_dict = {
                    "Tamil Token": s["raw_ta"], "ISO 15919": s["surface_iso"],
                    "Root Lemma": s["lemma"], "POS": s["pos"], "Slot Tag": s["tag"],
                    "Paradigm": s["paradigm"], "Mode": s["match_mode"],
                }
                for l_code, l_col in [("kn", "Kannada"), ("te", "Telugu"), ("ml", "Malayalam"), ("hi", "Hindi"), ("en", "English")]:
                    if s["tag"] == "RAW":
                        row_dict[l_col] = s["lemma"]
                    else:
                        syn_iso = translator.synthesize_slot(s["lemma"], s["tag"], l_code)
                        row_dict[l_col] = syn_iso if l_code == "en" else iso_to_native(syn_iso, l_code)
                enriched_rows.append(row_dict)
            df_slots = pd.DataFrame(enriched_rows)
            st.dataframe(df_slots, use_container_width=True, hide_index=True)
        st.divider()
