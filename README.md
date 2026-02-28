Digital Invitation Maker (Textual TUI)

Overview
- Single-file Python TUI for creating and managing digital invitations with a retro/cyberpunk terminal aesthetic.

Features
- Add invitations (`n` shortcut or the "[+] Add Card" button).
- Modal input for Event Name, Date & Time, Location, Description, and Icon.
- Card detail view with Edit, Export as TXT, and Delete actions.
- Persistence via `invitations.json` (loaded at startup and updated on save/delete).
- Keyboard-first interaction with optional mouse support.

Requirements
- Python 3.10+ (3.11 recommended)
- virtualenv/venv recommended
- Python package: `textual`

Installation
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1   # Windows PowerShell
pip install --upgrade pip
pip install textual
```

Run
```bash
python digital_invitation_maker.py
```

Files
- `digital_invitation_maker.py` — the single-file application
- `invitations.json` — stored invitations (created/updated by the app)

Notes
- Cards arrange side-by-side and wrap based on terminal width; if layout issues occur, report your terminal width and `textual` version.
- Exported `.txt` files are written to the current working directory.

Next Steps
- I can add search, sorting, pagination, or CSV export if you want — tell me which feature to prioritize.
