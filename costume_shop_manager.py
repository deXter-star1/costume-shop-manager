import streamlit as st
import sqlite3
import json
from google import genai
from google.genai import types
from google.genai import errors

st.set_page_config(page_title="Costume Shop", page_icon="🎭", layout="centered")
st.title("🎭 Costume Shop Manager")

DB = "costumes.db"

# --- Sidebar Settings ---
with st.sidebar:
    st.subheader("Settings")
    demo_mode = st.toggle("🎬 Demo Mode (fake data, no API key needed)", value=True)
    if not demo_mode:
        api_key = st.text_input("Gemini API key (optional, for photo auto-fill)", type="password")
    else:
        api_key = None

# --- Database: a real file that remembers your stock ---
def init_db():
    conn = sqlite3.connect(DB)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS costumes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT, category TEXT, size TEXT, color TEXT,
            total INTEGER DEFAULT 1, rented INTEGER DEFAULT 0, rate REAL DEFAULT 0
        )
    """)
    cols = [row[1] for row in conn.execute("PRAGMA table_info(costumes)").fetchall()]
    if "rate" not in cols:
        conn.execute("ALTER TABLE costumes ADD COLUMN rate REAL DEFAULT 0")
    conn.commit()
    conn.close()

def add_costume(name, category, size, color, total, rate):
    conn = sqlite3.connect(DB)
    conn.execute(
        "INSERT INTO costumes (name, category, size, color, total, rented, rate) VALUES (?, ?, ?, ?, ?, 0, ?)",
        (name, category, size, color, total, rate),
    )
    conn.commit()
    conn.close()

def get_costumes():
    conn = sqlite3.connect(DB)
    rows = conn.execute(
        "SELECT id, name, category, size, color, total, rented, rate FROM costumes ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return rows

def set_rented(costume_id, rented):
    conn = sqlite3.connect(DB)
    conn.execute("UPDATE costumes SET rented = ? WHERE id = ?", (rented, costume_id))
    conn.commit()
    conn.close()

def seed_demo_data():
    """Load demo inventory if in demo mode and DB is empty"""
    if get_costumes():
        return  # DB already has data
    
    demo_costumes = [
        ("Spider-Man Costume", "Superhero", "Kids M", "Red & Blue", 3, 200),
        ("Fairy Dress", "Fantasy", "Kids S", "Pink", 2, 150),
        ("Pirate Outfit", "Character", "Adult M", "Brown & Gold", 2, 300),
        ("Princess Gown", "Fantasy", "Kids L", "Purple", 1, 250),
        ("Zombie Makeup Kit", "Horror", "One Size", "Green", 5, 100),
        ("Ninja Black Suit", "Martial Arts", "Adult S", "Black", 2, 280),
    ]
    for name, cat, size, color, total, rate in demo_costumes:
        add_costume(name, cat, size, color, total, rate)

init_db()

# Load demo data if in demo mode
if demo_mode and not get_costumes():
    seed_demo_data()

# Seed the photo-form fields once
for k, default in [("pf_name", ""), ("pf_category", ""), ("pf_size", ""),
                   ("pf_color", ""), ("pf_total", 1), ("pf_rate", 0)]:
    if k not in st.session_state:
        st.session_state[k] = default

# Callback: save the photo-filled costume, then clear the fields
def add_from_photo():
    name = st.session_state.get("pf_name", "").strip()
    if not name:
        st.session_state["pf_msg"] = ("error", "Please enter at least a costume name.")
        return
    add_costume(
        name, st.session_state["pf_category"], st.session_state["pf_size"],
        st.session_state["pf_color"], int(st.session_state["pf_total"]),
        float(st.session_state["pf_rate"]),
    )
    st.session_state["pf_msg"] = ("success", f"Added '{name}' to inventory.")
    for key in ["pf_name", "pf_category", "pf_size", "pf_color"]:
        st.session_state[key] = ""
    st.session_state["pf_total"] = 1
    st.session_state["pf_rate"] = 0

# --- Add a costume ---
st.subheader("Add a costume")
tab_photo, tab_manual = st.tabs(["📸 Add by photo (AI)", "✍️ Add manually"])

with tab_photo:
    if demo_mode:
        st.info("📸 Photo auto-fill is disabled in demo mode. Use the **manual tab** to add costumes, or toggle off demo mode in the sidebar.")
    elif not api_key:
        st.info("Add your Gemini API key in the sidebar to use photo auto-fill.")
    
    if not demo_mode:
        photo = st.file_uploader("Costume photo", type=["jpg", "jpeg", "png", "webp"], key="pf_photo")

        if st.button("✨ Auto-fill from photo", type="primary", key="pf_analyze"):
            if not api_key:
                st.error("Paste your Gemini API key in the sidebar first.")
            elif photo is None:
                st.error("Upload a photo first.")
            else:
                try:
                    with st.spinner("Looking at the costume..."):
                        client = genai.Client(api_key=api_key)
                        image_part = types.Part.from_bytes(
                            data=photo.getvalue(), mime_type=photo.type or "image/jpeg"
                        )
                        prompt = (
                            "You are cataloging a costume for a rental shop. Look at the "
                            "costume in the image and return ONLY a JSON object with keys: "
                            "name, category, size, color. Keep values short. For size, give a "
                            "best guess like 'Kids M' or 'Adult L'. Example: "
                            '{"name": "Spider-Man costume", "category": "Superhero", '
                            '"size": "Kids M", "color": "Red and blue"}'
                        )
                        response = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=[prompt, image_part],
                            config=types.GenerateContentConfig(response_mime_type="application/json"),
                        )
                        data = json.loads(response.text)
                    st.session_state["pf_name"] = data.get("name", "")
                    st.session_state["pf_category"] = data.get("category", "")
                    st.session_state["pf_size"] = data.get("size", "")
                    st.session_state["pf_color"] = data.get("color", "")
                    st.rerun()
                except errors.ServerError:
                    st.warning("Gemini's busy. Wait a few seconds and try again.")
                except Exception as e:
                    st.error(f"Couldn't read that photo: {str(e)}. Try another image, or use the manual tab.")

        st.caption("AI fills these in — fix anything that's off, set stock & rate, then add.")
        st.text_input("Costume name", key="pf_name")
        st.text_input("Category", key="pf_category")
        pc1, pc2 = st.columns(2)
        pc1.text_input("Size", key="pf_size")
        pc2.text_input("Color", key="pf_color")
        pc3, pc4 = st.columns(2)
        pc3.number_input("How many in stock", min_value=1, step=1, key="pf_total")
        pc4.number_input("Rate ₹/day", min_value=0, step=10, key="pf_rate")
        st.button("Add to inventory", type="primary", key="pf_add", on_click=add_from_photo)
        if "pf_msg" in st.session_state:
            kind, text = st.session_state.pop("pf_msg")
            getattr(st, kind)(text)

with tab_manual:
    with st.form("add_form", clear_on_submit=True):
        name = st.text_input("Costume name")
        category = st.text_input("Category (e.g. Garba, Superhero, Animal)")
        m1, m2 = st.columns(2)
        size = m1.text_input("Size (e.g. Kids M, Adult L)")
        color = m2.text_input("Color")
        m3, m4 = st.columns(2)
        total = m3.number_input("How many in stock", min_value=1, value=1, step=1)
        rate = m4.number_input("Rate ₹/day (per costume)", min_value=0, value=0, step=10)
        submitted = st.form_submit_button("Add to inventory", type="primary")
        if submitted:
            if name.strip():
                add_costume(name, category, size, color, int(total), float(rate))
                st.success(f"Added {int(total)} × '{name}' at ₹{int(rate)}/day.")
            else:
                st.error("Please enter at least a costume name.")

# --- Inventory ---
st.subheader("Inventory")
all_costumes = get_costumes()

if not all_costumes:
    st.info("No costumes yet. Add your first one above.")
else:
    total_units = sum(c[5] for c in all_costumes)
    out_units = sum(c[6] for c in all_costumes)
    avail_units = total_units - out_units
    daily_income = sum(c[7] * c[6] for c in all_costumes)

    mcol1, mcol2, mcol3 = st.columns(3)
    mcol1.metric("Total units", total_units)
    mcol2.metric("Available", avail_units)
    mcol3.metric("Rented out", out_units)
    st.metric("Daily rental income (out now)", f"₹{daily_income:,.0f}",
              help="Daily rate × the number of costumes currently rented out")

    search = st.text_input("🔍 Search costumes (by name or category)")
    if search:
        qy = search.lower()
        costumes = [c for c in all_costumes if qy in c[1].lower() or qy in (c[2] or "").lower()]
    else:
        costumes = all_costumes

    st.write("")
    if not costumes:
        st.warning(f"No costumes match '{search}'.")
    for c in costumes:
        cid, cname, ccat, csize, ccolor, ctotal, crented, crate = c
        available = ctotal - crented
        box = st.container(border=True)
        box.markdown(f"**{cname}**  \n{ccat} · {csize} · {ccolor}")
        box.caption(f"🟢 {available} available · 🔴 {crented} out · 📦 {ctotal} total · 💸 ₹{int(crate)}/day")
        a, b, cc = box.columns([1, 1, 1])
        qty = a.number_input("Qty", min_value=1, value=1, step=1, key=f"qty_{cid}")
        if b.button("Rent out", key=f"rent_{cid}"):
            if int(qty) <= available:
                set_rented(cid, crented + int(qty))
                st.rerun()
            else:
                box.warning(f"Only {available} available to rent.")
        if cc.button("Return", key=f"return_{cid}"):
            if int(qty) <= crented:
                set_rented(cid, crented - int(qty))
                st.rerun()
            else:
                box.warning(f"Only {crented} are currently out.")
