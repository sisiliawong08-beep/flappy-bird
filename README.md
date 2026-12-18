# Food Bird - Streamlit Edition

A browser-playable version of Food Bird. The game is rendered with HTML5 Canvas and JavaScript inside Streamlit, so it does not require Pygame or a desktop display.

## Files
- `main.py` - Streamlit app and browser game
- `requirements.txt` - Python dependencies
- `assets/` - transparent PNG sprites

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
streamlit run main.py
```

## Deploy to Streamlit Community Cloud
1. Upload `main.py`, `requirements.txt`, and the entire `assets` folder to a GitHub repository.
2. In Streamlit Community Cloud, create an app from that repository.
3. Set the main file path to `main.py`.
4. Deploy.

Controls: Space / Up Arrow / click / tap to flap; Esc or P to pause.
