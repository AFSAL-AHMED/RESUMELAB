"""
Culture Mirroring Engine - The Psychological Chameleon
=======================================================
NLP-powered system that:
1. Scrapes company "About Us" / culture pages to extract a cultural vibe
2. Profiles the company on a 4-axis Culture Vector:
   - Formality    (Formal     <--> Casual)
   - Narration    (Technical  <--> Narrative)
   - Drive        (Competitive<--> Collaborative)
   - Energy       (Stable     <--> Disruptive)
3. Uses local Mistral (Ollama) to rewrite resume content to mirror the vibe
4. Produces a Tone Report alongside the mirrored resume content
"""

import re
import json
from typing import Dict, Tuple
import urllib.request
import urllib.error
from html.parser import HTMLParser
import ollama


# ─────────────────────────────────────────────────────────────
# Text Stripper (no external deps, built-in HTMLParser)
# ─────────────────────────────────────────────────────────────

class _TextExtractor(HTMLParser):
    """Lightweight HTML → plain-text stripper."""

    SKIP_TAGS = {"script", "style", "noscript", "head", "meta", "link", "svg", "path"}

    def __init__(self):
        super().__init__()
        self._skip = 0
        self.chunks: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() in self.SKIP_TAGS:
            self._skip += 1

    def handle_endtag(self, tag):
        if tag.lower() in self.SKIP_TAGS:
            self._skip = max(0, self._skip - 1)

    def handle_data(self, data):
        if self._skip == 0:
            text = data.strip()
            if text:
                self.chunks.append(text)

    def get_text(self) -> str:
        return " ".join(self.chunks)


def _strip_html(html: str) -> str:
    """Strip HTML tags and return clean text."""
    parser = _TextExtractor()
    parser.feed(html)
    return parser.get_text()


# ─────────────────────────────────────────────────────────────
# Scraper
# ─────────────────────────────────────────────────────────────

def scrape_company_vibe(url: str, max_chars: int = 4000) -> Tuple[str, str]:
    """
    Scrape plain text from a company culture / about-us URL.

    Returns:
        (raw_text, status_message)
    """
    if not url.startswith("http"):
        url = "https://" + url

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0 Safari/537.36"
        )
    }

    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=12) as resp:
            charset = "utf-8"
            content_type = resp.headers.get("Content-Type", "")
            if "charset=" in content_type:
                charset = content_type.split("charset=")[-1].strip()
            raw_html = resp.read().decode(charset, errors="replace")

        text = _strip_html(raw_html)
        # Collapse whitespace
        text = re.sub(r"\s{2,}", " ", text).strip()
        status = f"✅ Scraped {len(text):,} chars from {url}"
        return text[:max_chars], status

    except urllib.error.HTTPError as e:
        return "", f"❌ HTTP {e.code} — could not access {url}"
    except Exception as e:
        return "", f"❌ Scrape failed: {e}"


# ─────────────────────────────────────────────────────────────
# Culture Vector Classifier
# ─────────────────────────────────────────────────────────────

# Word banks for each axis (used as a lightweight heuristic scorer)
_AXIS_LEXICONS = {
    "formality": {
        "formal":   ["hereby", "pursuant", "stakeholder", "governance", "compliance",
                     "fiscal", "mandate", "enterprise", "policy", "regulations",
                     "quarter", "portfolio", "established", "respected", "professional"],
        "casual":   ["hey", "awesome", "hack", "vibe", "cool", "folks", "team",
                     "we're", "you'll", "startup", "hustle", "ship", "fun",
                     "passionate", "excited", "bold", "daring", "disrupt"],
    },
    "narration": {
        "technical": ["algorithm", "architecture", "infrastructure", "latency",
                      "scalable", "microservice", "pipeline", "api", "database",
                      "deployment", "framework", "code", "engineering", "system"],
        "narrative": ["story", "impact", "community", "people", "journey",
                      "inspire", "human", "empathy", "meaningful", "connect",
                      "lives", "culture", "diverse", "belonging", "mission"],
    },
    "drive": {
        "competitive": ["leader", "win", "best", "outperform", "dominate", "market",
                        "ambitious", "aggressive", "goal", "target", "results",
                        "revenue", "growth", "exceed", "number one"],
        "collaborative": ["together", "partner", "inclusive", "support", "community",
                          "trust", "empower", "shared", "collective", "co-create",
                          "open", "transparent", "team", "collaboration"],
    },
    "energy": {
        "stable":    ["reliable", "heritage", "trusted", "proven", "consistent",
                      "foundation", "legacy", "steady", "enduring", "established",
                      "century", "tradition", "integrity", "robust"],
        "disruptive": ["innovate", "disrupt", "reinvent", "revolution", "bold",
                       "frontier", "unprecedented", "transform", "moonshot",
                       "future", "challenge", "break", "build", "move fast"],
    },
}


def _score_text(text: str, bank_a: list[str], bank_b: list[str]) -> float:
    """
    Score the text on a 0-1 scale between two poles.
    0 = fully pole-A, 1 = fully pole-B.
    """
    lower = text.lower()
    count_a = sum(1 for w in bank_a if w in lower)
    count_b = sum(1 for w in bank_b if w in lower)
    total = count_a + count_b
    if total == 0:
        return 0.5  # neutral
    return count_b / total


def build_culture_vector(text: str) -> Dict:
    """
    Produce a 4-axis Culture Vector from scraped company text.

    Returns a dict with scores (0-1) and human-readable labels.
    """
    f_score = _score_text(text,
                          _AXIS_LEXICONS["formality"]["formal"],
                          _AXIS_LEXICONS["formality"]["casual"])

    n_score = _score_text(text,
                          _AXIS_LEXICONS["narration"]["technical"],
                          _AXIS_LEXICONS["narration"]["narrative"])

    d_score = _score_text(text,
                          _AXIS_LEXICONS["drive"]["competitive"],
                          _AXIS_LEXICONS["drive"]["collaborative"])

    e_score = _score_text(text,
                          _AXIS_LEXICONS["energy"]["stable"],
                          _AXIS_LEXICONS["energy"]["disruptive"])

    def _label(score: float, low: str, mid: str, high: str) -> str:
        if score < 0.35:   return low
        if score < 0.65:   return mid
        return high

    vector = {
        "formality":    {"score": round(f_score, 2),
                         "label": _label(f_score, "Very Formal", "Balanced", "Very Casual"),
                         "pole_low": "Formal", "pole_high": "Casual"},
        "narration":    {"score": round(n_score, 2),
                         "label": _label(n_score, "Very Technical", "Balanced", "Very Narrative"),
                         "pole_low": "Technical", "pole_high": "Narrative"},
        "drive":        {"score": round(d_score, 2),
                         "label": _label(d_score, "Highly Competitive", "Balanced", "Highly Collaborative"),
                         "pole_low": "Competitive", "pole_high": "Collaborative"},
        "energy":       {"score": round(e_score, 2),
                         "label": _label(e_score, "Very Stable", "Balanced", "Very Disruptive"),
                         "pole_low": "Stable", "pole_high": "Disruptive"},
    }

    # Derive an overall Persona label
    persona = _derive_persona(f_score, n_score, d_score, e_score)
    vector["persona"] = persona

    return vector


def _derive_persona(f: float, n: float, d: float, e: float) -> str:
    """Map culture scores to an archetypal persona name."""
    # Rules: rough quadrant mapping
    if e > 0.6 and f > 0.55:                           return "The Disruptive Tribe"
    if e > 0.6 and f <= 0.55:                           return "The Aggressive Innovator"
    if e < 0.4 and f < 0.4:                             return "The Corporate Fortress"
    if e < 0.4 and d > 0.55:                            return "The Steady Community"
    if d > 0.55 and n > 0.55:                           return "The Human-First Mission"
    if d < 0.4 and n < 0.4:                             return "The High-Performance Machine"
    if f > 0.55 and e > 0.4:                            return "The Builder Collective"
    return "The Balanced Professional"


# ─────────────────────────────────────────────────────────────
# Tone Rewriter via Ollama
# ─────────────────────────────────────────────────────────────

def _build_mirror_prompt(fields: Dict, vector: Dict, company_name: str) -> str:
    """Build a hyper-specific rewriting prompt for Mistral."""

    persona     = vector["persona"]
    formality   = vector["formality"]["label"]
    narration   = vector["narration"]["label"]
    drive       = vector["drive"]["label"]
    energy      = vector["energy"]["label"]

    # Generate concrete tone instructions based on scores
    tone_rules = []

    if vector["formality"]["score"] > 0.6:   # casual
        tone_rules.append("Use conversational, high-energy language. Contractions are fine. Sound like a passionate builder.")
        tone_rules.append("Prefer verbs like: 'shipped', 'hacked', 'owned', 'drove', 'built', 'launched'.")
    else:                                       # formal
        tone_rules.append("Use formal, precise language. No contractions. Sound like a strategic steward.")
        tone_rules.append("Prefer verbs like: 'architected', 'spearheaded', 'orchestrated', 'governed', 'delivered'.")

    if vector["energy"]["score"] > 0.6:      # disruptive
        tone_rules.append("Emphasise speed, change, and innovation. Quantify disruption metrics.")
    else:
        tone_rules.append("Emphasise reliability, scale, and long-term impact.")

    if vector["drive"]["score"] > 0.6:       # collaborative
        tone_rules.append("Highlight teamwork and collective outcomes over personal wins.")
    else:
        tone_rules.append("Highlight personal ownership, results, and competitive achievements.")

    if vector["narration"]["score"] > 0.6:   # narrative
        tone_rules.append("Use storytelling elements: WHY you did it, not just WHAT.")
    else:
        tone_rules.append("Be terse and technical. Let stats and system names speak.")

    rules_text = "\n".join(f"   {i+1}. {r}" for i, r in enumerate(tone_rules))

    return f"""You are the world's most advanced Cultural Tone Rewriter for resumes.

TARGET COMPANY: {company_name}
CULTURAL PERSONA: {persona}
CULTURE VECTOR:
  • Formality   : {formality}
  • Narration   : {narration}
  • Drive       : {drive}
  • Energy      : {energy}

TONE RULES FOR THIS COMPANY:
{rules_text}

REWRITING TASK:
Take the user's resume content below and rewrite ONLY the text values — do NOT change structure.
Mirror the exact cultural tone defined above. Do NOT invent new facts. Keep all proper nouns, companies, and dates intact.

RESUME CONTENT TO REWRITE:
{json.dumps(fields, indent=2)}

Return ONLY a JSON object with the SAME keys as above but rewritten values.
No explanations. No markdown. Only valid JSON."""


def mirror_resume_to_culture(
    resume_fields: Dict,
    company_url: str,
    company_name: str,
    model: str = "mistral"
) -> Dict:
    """
    Full pipeline: scrape → profile → rewrite.

    Args:
        resume_fields : dict with resume text fields to rewrite
        company_url   : URL to company "About Us" / culture page
        company_name  : display name of the company
        model         : Ollama model to use

    Returns:
        {
          "mirrored_fields": {...},
          "culture_vector":  {...},
          "scrape_status":   str,
          "tone_report":     str
        }
    """

    # Step 1 — Scrape
    print(f"\n🌐 Scraping cultural vibe from: {company_url}")
    vibe_text, scrape_status = scrape_company_vibe(company_url)
    print(f"   {scrape_status}")

    if not vibe_text:
        print("⚠️  No text scraped. Using URL-based heuristic only.")
        vibe_text = company_name  # fallback – Ollama will infer from name alone

    # Step 2 — Profile
    print(f"\n🧠 Profiling culture vector for: {company_name}")
    vector = build_culture_vector(vibe_text)

    print(f"\n📊 Culture Vector:")
    for axis, data in vector.items():
        if axis == "persona":
            print(f"   🎭 Persona   : {data}")
        else:
            bar = "█" * int(data["score"] * 20) + "░" * (20 - int(data["score"] * 20))
            print(f"   {axis.capitalize():12} [{bar}] {data['label']}")

    # Step 3 — Rewrite via Ollama
    print(f"\n✍️  Rewriting resume to mirror '{vector['persona']}' tone ...")
    prompt = _build_mirror_prompt(resume_fields, vector, company_name)

    try:
        response = ollama.chat(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            format="json"
        )
        mirrored = json.loads(response["message"]["content"])
    except json.JSONDecodeError:
        print("⚠️  JSON parse failed, returning original fields.")
        mirrored = resume_fields
    except Exception as e:
        print(f"⚠️  Ollama error: {e}. Returning original fields.")
        mirrored = resume_fields

    # Step 4 — Tone Report
    tone_report = _generate_tone_report(vector, company_name)

    return {
        "mirrored_fields":  mirrored,
        "culture_vector":   vector,
        "scrape_status":    scrape_status,
        "tone_report":      tone_report,
    }


def _generate_tone_report(vector: Dict, company_name: str) -> str:
    """Generate a human-readable tone transformation report."""
    lines = [
        f"🎭 Culture Mirror Report — {company_name}",
        "=" * 50,
        f"  Persona Archetype : {vector['persona']}",
        "",
        "  4-Axis Breakdown:",
    ]
    for axis in ["formality", "narration", "drive", "energy"]:
        d = vector[axis]
        score_pct = int(d["score"] * 100)
        lines.append(
            f"    {axis.capitalize():12}  {d['pole_low']:>15} ◄{'█'*int(d['score']*10)}{'░'*(10-int(d['score']*10))}► {d['pole_high']:<15}  ({score_pct}% toward {d['pole_high']})"
        )

    lines += [
        "",
        "  What Changed in Your Resume:",
        "    • Vocabulary pivoted to match cultural lexicon",
        "    • Sentence energy aligned to company rhythm",
        "    • Achievement framing adjusted for cultural drive",
        "    • Tone calibrated to trigger 'culture fit' recognition",
    ]
    return "\n".join(lines)


# ─────────────────────────────────────────────────────────────
# Streamlit UI Component (importable by dashboard.py)
# ─────────────────────────────────────────────────────────────

def render_culture_mirror_ui():
    """
    Standalone Streamlit UI for the Culture Mirroring Engine.
    Import this and call it inside a Streamlit app tab.
    """
    try:
        import streamlit as st
    except ImportError:
        print("Streamlit not installed.")
        return

    st.markdown("### 🦎 Culture Mirroring Engine — *The Psychological Chameleon*")
    st.markdown(
        "> Rewrite your resume's **tone and vocabulary** to psychologically mirror "
        "a company's cultural DNA — triggering an instant *'They are one of us'* reaction in the recruiter."
    )

    with st.expander("📖 How It Works", expanded=False):
        st.markdown("""
**Step 1 — Vibe Scraping**: We fetch the company's *About Us* or culture page and extract raw text.

**Step 2 — 4-Axis Culture Vector**: An NLP lexicon scores the company on:
- **Formality** (Formal ↔ Casual)
- **Narration** (Technical ↔ Narrative/Human)
- **Drive** (Competitive ↔ Collaborative)
- **Energy** (Stable ↔ Disruptive)

**Step 3 — AI Tone Rewrite**: Mistral (local Ollama) rewrites your resume fields to mirror the exact tone.

**Step 4 — Tone Report**: A detailed report explains what changed and why.
        """)

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        company_name = st.text_input("🏢 Company Name", placeholder="e.g., Google DeepMind")
        company_url  = st.text_input("🌐 Culture / About-Us URL", placeholder="e.g., https://about.google/intl/ALL_us/our-story/")

    with col2:
        model = st.selectbox("🤖 Ollama Model", ["mistral", "mistral:7b", "llama2", "phi"], index=0)
        st.markdown("")
        st.markdown("")
        st.info("💡 Tip: Use the company's 'About', 'Culture', or 'Careers' page for best results.")

    st.markdown("#### ✏️ Your Resume Content (fields to be mirrored)")
    st.markdown("_Paste the key text sections of the resume you want to tone-shift._")

    c1, c2 = st.columns(2)
    with c1:
        summary   = st.text_area("Professional Summary", height=100,
                                  placeholder="Passionate software engineer with 3+ years ...")
        work_desc = st.text_area("Work Experience Description", height=120,
                                  placeholder="Built APIs, reduced latency by 40% ...")
    with c2:
        project1  = st.text_area("Project Description", height=100,
                                  placeholder="Developed a real-time analytics dashboard ...")
        achievements = st.text_area("Achievements / Certifications", height=120,
                                     placeholder="Won hackathon, AWS certified ...")

    if st.button("🦎 Mirror My Resume to This Culture", type="primary", use_container_width=True):
        if not company_name or not company_url:
            st.error("❌ Please provide both a Company Name and a Culture URL.")
            return

        resume_fields = {
            "Professional Summary": summary,
            "Work Description": work_desc,
            "Project Description": project1,
            "Achievements": achievements,
        }
        # Drop empty fields
        resume_fields = {k: v for k, v in resume_fields.items() if v.strip()}

        if not resume_fields:
            st.error("❌ Please fill in at least one resume field.")
            return

        with st.spinner(f"🌐 Scraping {company_url}..."):
            vibe_text, scrape_status = scrape_company_vibe(company_url)

        st.caption(scrape_status)

        with st.spinner("🧠 Profiling culture vector..."):
            vector = build_culture_vector(vibe_text if vibe_text else company_name)

        # Show culture vector as metrics
        st.markdown("#### 📊 Culture Vector for " + company_name)
        m1, m2, m3, m4 = st.columns(4)
        axis_cols = [m1, m2, m3, m4]
        axis_names = ["formality", "narration", "drive", "energy"]
        emojis = ["🎩", "📖", "⚡", "🚀"]
        for col, axis, emoji in zip(axis_cols, axis_names, emojis):
            with col:
                d = vector[axis]
                st.metric(
                    label=f"{emoji} {axis.capitalize()}",
                    value=d["label"],
                    delta=f"{int(d['score']*100)}% toward {d['pole_high']}"
                )

        persona_colors = {
            "The Disruptive Tribe":        "#FF6B6B",
            "The Aggressive Innovator":    "#FF9F43",
            "The Corporate Fortress":      "#2C3E50",
            "The Steady Community":        "#27AE60",
            "The Human-First Mission":     "#8E44AD",
            "The High-Performance Machine":"#E74C3C",
            "The Builder Collective":      "#E67E22",
            "The Balanced Professional":   "#2980B9",
        }
        persona = vector["persona"]
        color   = persona_colors.get(persona, "#555")
        st.markdown(
            f"<div style='background:{color};color:white;padding:12px 20px;"
            f"border-radius:10px;text-align:center;font-size:18px;font-weight:bold;margin:12px 0'>"
            f"🎭 Persona Archetype: {persona}</div>",
            unsafe_allow_html=True
        )

        st.divider()

        with st.spinner("✍️ Rewriting resume with Mistral AI..."):
            prompt = _build_mirror_prompt(resume_fields, vector, company_name)
            try:
                response = ollama.chat(
                    model=model,
                    messages=[{"role": "user", "content": prompt}],
                    format="json"
                )
                mirrored = json.loads(response["message"]["content"])
            except Exception as e:
                st.error(f"❌ Ollama error: {e}")
                return

        st.markdown("#### ✅ Mirrored Resume Content")
        st.success("Your resume has been **culture-calibrated** to match the company's DNA.")

        for field, original in resume_fields.items():
            rewritten = mirrored.get(field, original)
            with st.expander(f"📝 {field}", expanded=True):
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown("**Before (Original)**")
                    st.text_area("", value=original, height=120, key=f"orig_{field}", disabled=True)
                with col_b:
                    st.markdown("**After (Culture-Mirrored)**")
                    st.text_area("", value=rewritten, height=120, key=f"mirrored_{field}")

        # Tone Report
        report = _generate_tone_report(vector, company_name)
        with st.expander("📋 Full Tone Report", expanded=False):
            st.code(report, language=None)

        # Download mirrored JSON
        st.download_button(
            label="💾 Download Mirrored Fields (JSON)",
            data=json.dumps(mirrored, indent=2),
            file_name=f"mirrored_resume_{company_name.replace(' ', '_')}.json",
            mime="application/json"
        )


# ─────────────────────────────────────────────────────────────
# CLI Entry Point
# ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 60)
    print("🦎  CULTURE MIRRORING ENGINE — The Psychological Chameleon")
    print("=" * 60)

    # ── Demo: Test two opposite company cultures ──
    demo_fields = {
        "Professional Summary": (
            "Software engineer with 3 years of experience building web applications. "
            "Strong in Python and React. Good team player with attention to detail."
        ),
        "Work Description": (
            "Developed backend APIs and improved system performance. "
            "Worked with the team to deliver features on schedule."
        ),
        "Project Description": (
            "Built an e-commerce platform with payment integration. "
            "Used Django and PostgreSQL. Deployed on AWS."
        ),
    }

    DEMOS = [
        {
            "name": "Stripe",
            "url": "https://stripe.com/en-in/about",
        },
        {
            "name": "Deutsche Bank",
            "url": "https://www.db.com/company/about-us.htm",
        },
    ]

    for demo in DEMOS:
        print(f"\n{'─'*60}")
        result = mirror_resume_to_culture(
            resume_fields=demo_fields,
            company_url=demo["url"],
            company_name=demo["name"],
        )
        print("\n" + result["tone_report"])
        print("\n📝 Sample Mirrored Summary:")
        summary = result["mirrored_fields"].get("Professional Summary", "(no change)")
        print(f"   {summary[:300]}")
        print(f"\n   Scrape status: {result['scrape_status']}")
