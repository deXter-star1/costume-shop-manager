# 🎭 Costume Shop Manager

A **Streamlit-based inventory management system** for costume rental shops. Track stock, manage rentals, calculate daily income, and auto-catalog costumes using AI vision.

## Live Demo

🔗 **[Open the live app](https://costume-shop-dex.streamlit.app/)**

**Demo mode is enabled by default** — no API key needed. Toggle it off in the sidebar to enable photo auto-fill.

## Features

✅ **Inventory Tracking**
- Add costumes manually or via photo (with Gemini Vision AI)
- Track total stock, available units, and rented costumes
- Search by name or category

✅ **Rental Management**
- Log costume rentals and returns
- Set daily rental rates (₹/day per costume)
- Real-time availability display

✅ **Dashboard Metrics**
- Total units in inventory
- Available vs. rented out
- Daily rental income calculation

✅ **Photo Auto-Fill** (Gemini API)
- Upload a costume photo
- AI extracts: name, category, size, color
- Manual refinement before adding to inventory

✅ **Demo Mode**
- Pre-loaded with sample costumes
- Full functionality without any API key
- Perfect for testing or showcasing

## Setup

### Option 1: Use the Live App (No Setup)

Just visit [costume-shop-dex.streamlit.app](https://costume-shop-dex.streamlit.app/) — demo mode works instantly.

### Option 2: Run Locally

**Prerequisites:**
- Python 3.8+
- pip

**Installation:**

```bash
git clone https://github.com/deXter-star1/costume-shop-manager.git
cd costume-shop-manager
pip install -r requirements.txt
```

**Run:**

```bash
streamlit run costume_shop_manager.py
```

Then open `http://localhost:8501` in your browser.

### Option 3: Deploy to Streamlit Cloud

1. Push this repo to GitHub
2. Go to [streamlit.io/cloud](https://streamlit.io/cloud)
3. Click **"New app"**
4. Select your repo, branch, and `costume_shop_manager.py`
5. Deploy!

**For photo auto-fill in production:**
- Go to your Streamlit Cloud app settings
- Add secret: `GEMINI_API_KEY` = your Gemini API key
- Reference it in the sidebar input

## Using Photo Auto-Fill

1. Turn off **Demo Mode** in the sidebar
2. Paste your Gemini API key
3. Upload a costume photo
4. Click **"✨ Auto-fill from photo"**
5. Review the extracted details and adjust if needed
6. Set stock quantity and rental rate
7. Click **"Add to inventory"**

**Get a free Gemini API key:** [ai.google.dev](https://ai.google.dev)

## Tech Stack

- **Frontend:** Streamlit
- **Database:** SQLite (local `costumes.db`)
- **AI:** Google Generative AI (Gemini Vision)
- **Language:** Python

## File Structure

```
costume-shop-manager/
├── costume_shop_manager.py    # Main app
├── requirements.txt            # Python dependencies
├── .gitignore                  # Git ignore rules
├── .streamlit/
│   └── secrets.toml.example    # Example secrets config
└── README.md                   # This file
```

## Development

### Running Tests Locally

```bash
streamlit run costume_shop_manager.py
```

Then interact with the UI — add/rent/return costumes, try search, toggle demo mode.

### Data Storage

- Costumes are stored in `costumes.db` (SQLite)
- Each record: name, category, size, color, total stock, rented count, daily rate
- Demo mode seeds with sample data on first run

### Modifying Demo Data

Edit the `seed_demo_data()` function in `costume_shop_manager.py` to change sample costumes.

## API Key Setup

### For Local Development

Create `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "your-key-here"
```

Streamlit automatically loads this (and it's in `.gitignore`, so it won't be committed).

### For Streamlit Cloud

1. Deploy the app
2. Go to app settings (gear icon, top right)
3. Click **"Secrets"**
4. Add: `GEMINI_API_KEY = your-key-here`
5. Redeploy

## Troubleshooting

**"Gemini's busy" error:**
- Wait a few seconds and try again—Google's API has rate limits

**Photo upload fails:**
- Check image format (JPG, PNG, WebP supported)
- Try a different photo
- Fall back to manual entry in the **"Add manually"** tab

**Demo data not showing:**
- Clear browser cache or restart the app
- Check that demo mode is enabled in the sidebar

**API key not working:**
- Verify it's a valid Gemini API key from [ai.google.dev](https://ai.google.dev)
- Check for trailing whitespace in the key
- Regenerate if expired

## Future Enhancements

- Export inventory to CSV/PDF
- Customer booking system
- Email reminders for overdue rentals
- Multi-user support with authentication
- Analytics dashboard (revenue trends, popular costumes)

## License

MIT

## Contact

**GitHub:** [deXter-star1](https://github.com/deXter-star1)  
**Email:** mahatme.dev1@gmail.com

---

**Made with ❤️ using Streamlit**
