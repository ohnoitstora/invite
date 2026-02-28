from textual.app import App, ComposeResult
from textual.widgets import Button, Input, TextArea, Static, Select
from textual.containers import Grid, Container
from textual.screen import ModalScreen
from textual.binding import Binding
import json
from typing import Optional

# Map select values back to an emoji for display/storage
ICON_MAP = {
    "party": "🎉",
    "birthday": "🎂",
    "music": "🎶",
    "art": "🎨",
}

# Embedded CSS for styling
GLOBAL_CSS = """
Screen {
    background: black;
    color: #00FF00;
}

Button {
    background: #222;
    border: solid #00FF00;
    color: #00FF00;
}

ModalScreen {
    background: rgba(0, 0, 0, 0.9);
    border: solid #00FF00;
}

.card {
    border: solid #00FF00;
    padding: 1 2;
    margin: 0 1;
    background: #000;
    width: 36;
    min-height: 5;
    content-align: left middle;
}
"""

class InvitationCard(Static):
    def __init__(self, event_name, date_time, location, description, icon):
        super().__init__()
        # apply the CSS class so the global `.card` rules style this widget
        try:
            self.add_class("card")
        except Exception:
            # fallback for older textual versions
            self.classes = "card"
        # store card data dict for easy updates
        self.card_data = {
            "event_name": event_name,
            "date_time": date_time,
            "location": location,
            "description": description,
            "icon": icon,
        }
        self.event_name = event_name
        self.date_time = date_time
        self.location = location
        self.description = description
        self.icon = icon
        self.update_content()

    def update_content(self):
        self.update(f"""
{self.icon} {self.event_name}
Date & Time: {self.date_time}
Location: {self.location}
Description: {self.description}
        """)

    def on_click(self, event) -> None:
        # Open detail modal when card is clicked
        try:
            self.app.push_screen(CardDetailModal(self.card_data, self))
        except Exception:
            pass

class AddCardModal(ModalScreen):
    def __init__(self, initial: Optional[dict] = None, on_save=None) -> None:
        super().__init__()
        self.initial = initial or {}
        self.on_save = on_save

    def compose(self) -> ComposeResult:
        yield Input(placeholder="Event Name", id="event_name")
        yield Input(placeholder="Date & Time", id="date_time")
        yield Input(placeholder="Location", id="location")
        yield TextArea(placeholder="Description", id="description")
        yield Select(options=[("🎉", "party"), ("🎂", "birthday"), ("🎶", "music"), ("🎨", "art")], id="icon")
        yield Button("Save", id="save")
        yield Button("Cancel", id="cancel")

    def on_mount(self) -> None:
        # Prefill values when editing
        if self.initial:
            try:
                self.query_one("#event_name").value = self.initial.get("event_name", "")
                self.query_one("#date_time").value = self.initial.get("date_time", "")
                self.query_one("#location").value = self.initial.get("location", "")
                # TextArea may use .value or .text
                desc = self.initial.get("description", "")
                desc_widget = self.query_one("#description")
                if hasattr(desc_widget, "value"):
                    desc_widget.value = desc
                elif hasattr(desc_widget, "text"):
                    desc_widget.text = desc
                # map emoji back to select raw value
                raw = None
                for k, v in ICON_MAP.items():
                    if v == self.initial.get("icon"):
                        raw = k
                        break
                if raw:
                    try:
                        self.query_one("#icon").value = raw
                    except Exception:
                        pass
            except Exception:
                pass

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "save":
            self.save_card()
        elif event.button.id == "cancel":
            self.app.pop_screen()

    def save_card(self):
        # Safely read input values; TextArea may provide .text instead of .value
        event_name = getattr(self.query_one("#event_name"), "value", "").strip()
        date_time = getattr(self.query_one("#date_time"), "value", "").strip()
        location = getattr(self.query_one("#location"), "value", "").strip()

        desc_widget = self.query_one("#description")
        description = ""
        for attr in ("value", "text", "renderable"):
            if hasattr(desc_widget, attr):
                val = getattr(desc_widget, attr)
                description = str(val) if val is not None else ""
                break

        icon_widget = self.query_one("#icon")
        raw_icon = getattr(icon_widget, "value", None)
        icon = ICON_MAP.get(raw_icon, raw_icon if raw_icon is not None else "")

        card_data = {
            "event_name": event_name,
            "date_time": date_time,
            "location": location,
            "description": description,
            "icon": icon,
        }

        # If an on_save callback is provided (used for edit), call it
        if callable(self.on_save):
            try:
                self.on_save(card_data)
            except Exception:
                pass
            self.app.pop_screen()
            return

        # Default save behavior (append)
        try:
            with open("invitations.json", "r", encoding="utf-8") as file:
                try:
                    invitations = json.load(file)
                except json.JSONDecodeError:
                    invitations = []
        except FileNotFoundError:
            invitations = []

        invitations.append(card_data)

        with open("invitations.json", "w", encoding="utf-8") as file:
            json.dump(invitations, file, indent=4, ensure_ascii=False)

        # Add card to the main screen and close modal
        self.app.add_card_to_showcase(card_data)
        self.app.pop_screen()


class CardDetailModal(ModalScreen):
    def __init__(self, card_data: dict, card_widget: InvitationCard) -> None:
        super().__init__()
        self.card_data = card_data
        self.card_widget = card_widget

    def compose(self) -> ComposeResult:
        text = f"{self.card_data.get('icon','')} {self.card_data.get('event_name','')}\n\n"
        text += f"Date & Time: {self.card_data.get('date_time','')}\n"
        text += f"Location: {self.card_data.get('location','')}\n\n"
        text += f"{self.card_data.get('description','')}\n"
        yield Static(text, id="detail_text")
        # Toolbar
        yield Container(
            Button("Edit", id="edit"),
            Button("Export as TXT", id="export"),
            Button("Delete", id="delete"),
            Button("Close", id="close"),
            id="toolbar",
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        btn = event.button.id
        if btn == "close":
            self.app.pop_screen()
        elif btn == "export":
            # write .txt file
            name = self.card_data.get("event_name", "invitation").strip() or "invitation"
            safe = "".join(c for c in name if c.isalnum() or c in (" ","-","_")).rstrip()
            filename = f"{safe}.txt"
            with open(filename, "w", encoding="utf-8") as f:
                f.write(f"{self.card_data.get('icon','')} {self.card_data.get('event_name','')}\n")
                f.write(f"Date & Time: {self.card_data.get('date_time','')}\n")
                f.write(f"Location: {self.card_data.get('location','')}\n\n")
                f.write(self.card_data.get('description',''))
            # keep modal open
        elif btn == "delete":
            # remove from JSON and UI
            try:
                with open("invitations.json", "r", encoding="utf-8") as file:
                    try:
                        invitations = json.load(file)
                    except json.JSONDecodeError:
                        invitations = []
            except FileNotFoundError:
                invitations = []

            # find and remove first matching entry
            for i, it in enumerate(invitations):
                if (it.get("event_name") == self.card_data.get("event_name") and
                    it.get("date_time") == self.card_data.get("date_time") and
                    it.get("location") == self.card_data.get("location")):
                    invitations.pop(i)
                    break

            with open("invitations.json", "w", encoding="utf-8") as file:
                json.dump(invitations, file, indent=4, ensure_ascii=False)

            # remove widget
            try:
                self.card_widget.remove()
            except Exception:
                pass
            # also remove from app list if present
            try:
                self.app.cards.remove(self.card_widget)
            except Exception:
                pass

            self.app.pop_screen()
        elif btn == "edit":
            # open AddCardModal with initial data and an on_save callback that updates this card
            def on_save_callback(new_data: dict):
                # update JSON
                try:
                    with open("invitations.json", "r", encoding="utf-8") as file:
                        try:
                            invitations = json.load(file)
                        except json.JSONDecodeError:
                            invitations = []
                except FileNotFoundError:
                    invitations = []

                # replace first matching
                replaced = False
                for i, it in enumerate(invitations):
                    if (it.get("event_name") == self.card_data.get("event_name") and
                        it.get("date_time") == self.card_data.get("date_time") and
                        it.get("location") == self.card_data.get("location")):
                        invitations[i] = new_data
                        replaced = True
                        break
                if not replaced:
                    invitations.append(new_data)

                with open("invitations.json", "w", encoding="utf-8") as file:
                    json.dump(invitations, file, indent=4, ensure_ascii=False)

                # update widget
                self.card_widget.card_data = new_data
                self.card_widget.event_name = new_data.get("event_name", "")
                self.card_widget.date_time = new_data.get("date_time", "")
                self.card_widget.location = new_data.get("location", "")
                self.card_widget.description = new_data.get("description", "")
                self.card_widget.icon = new_data.get("icon", "")
                self.card_widget.update_content()
                # update local reference
                self.card_data = new_data

            self.app.push_screen(AddCardModal(initial=self.card_data, on_save=on_save_callback))

class DigitalInvitationApp(App):
    CSS = GLOBAL_CSS
    BINDINGS = [
        Binding("n", "add_card", "Add Card"),
        Binding("q", "quit", "Quit")
    ]

    def __init__(self):
        super().__init__()
        self.cards = []

    def compose(self) -> ComposeResult:
        yield Container(id="showcase")
        yield Button("[+] Add Card", id="add_card")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "add_card":
            self.action_add_card()

    def action_add_card(self):
        self.push_screen(AddCardModal())

    def add_card_to_showcase(self, card_data):
        card = InvitationCard(
            card_data["event_name"],
            card_data["date_time"],
            card_data["location"],
            card_data["description"],
            card_data["icon"]
        )
        self.cards.append(card)
        self.query_one("#showcase").mount(card)

    def on_mount(self):
        showcase = self.query_one("#showcase")
        # Arrange children horizontally and allow wrapping to next line
        showcase.styles.flex_direction = "row"
        showcase.styles.flex_wrap = "wrap"
        showcase.styles.gap = 1
        # Let the showcase grow and be scrollable when content exceeds the view
        showcase.styles.height = "1fr"
        showcase.styles.overflow_y = "auto"
        showcase.styles.overflow_x = "hidden"

        # Load existing cards from JSON file (use UTF-8 and tolerate decode errors)
        try:
            with open("invitations.json", "r", encoding="utf-8") as file:
                try:
                    invitations = json.load(file)
                except json.JSONDecodeError:
                    invitations = []
                for card_data in invitations:
                    self.add_card_to_showcase(card_data)
        except FileNotFoundError:
            pass

if __name__ == "__main__":
    DigitalInvitationApp().run()