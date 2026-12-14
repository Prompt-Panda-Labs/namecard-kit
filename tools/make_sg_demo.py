#!/usr/bin/env python3
"""Writes the Singapore demo configs from tools/demo_brand.json (all businesses and people are fictional).
Usage: python3 tools/make_sg_demo.py"""
import json
from pathlib import Path

R = Path(__file__).resolve().parent.parent
b = json.loads((R / "tools" / "demo_brand.json").read_text())
d = b["domain"]
cafe = {
    "brand": {
        "name": b["name"], "website": f"https://{d}",
        "logo_light": "assets/logo-light.png", "logo_dark": "assets/logo-dark.png", "mark": "assets/mark.png",
        "colors": {"primary": "#B91C1C", "secondary": "#78350F", "dark": "#1A1210", "light": "#FBF5EC"},
    },
    "people": [
        {"name": "Lim Jia Hui", "given_name": "Jia Hui", "family_name": "Lim", "title": "Founder & Head Roaster",
         "email": f"jiahui@{d}", "phone": "+65 8000 0142", "photo": "assets/jiahui-cutout.png"},
        {"name": "Muhammad Faris", "given_name": "Muhammad", "family_name": "Faris", "title": "Café Manager",
         "email": f"faris@{d}", "phone": "+65 8000 0167", "photo": "assets/faris-photo.jpg"},
        {"name": "Priya Nair", "title": "Wholesale & Kopitiam Partnerships", "email": f"priya@{d}", "phone": "+65 8000 0189",
         "links": [{"label": "LinkedIn", "icon": "linkedin", "url": f"https://{d}/priya-linkedin"},
                   {"label": "Wholesale enquiry", "icon": "calendar", "url": f"https://{d}/wholesale"}]},
    ],
    "print": {"sides": "double", "size": "sg", "bleed_mm": 2, "safe_mm": 4, "png_dpi": 600},
    "front": {"show_website": True},
    "back": {"heading": "Small-batch kopi, roasted the old-school way", "lines": ["Open daily 7am – 6pm · 18 Kopitiam Lane #01-08"]},
    "links": [
        {"label": "Instagram", "icon": "instagram", "url": f"https://{d}/instagram"},
        {"label": "Order beans", "icon": "shop", "url": f"https://{d}/order"},
        {"label": "Find us", "icon": "map", "url": f"https://{d}/map"},
    ],
    "design": {"themes": ["midnight", "gradient", "paper"], "window_style": "hud"},
    "digital": {"theme": "midnight", "whatsapp": True, "whatsapp_text": "Hi! I'm enquiring about ", "base_url": f"https://{d}/card"},
}
aircon = {
    "brand": {"name": "Breezeway Aircon", "contact_org": "Breezeway Aircon Services", "website": "https://breezeway.example",
              "colors": {"primary": "#1D4ED8", "secondary": "#0D9488", "dark": "#06121F", "light": "#F1F7FB"}},
    "people": [{"name": "Rajesh Kumar", "title": "Owner & Lead Technician", "email": "rajesh@breezeway.example", "phone": "+65 8000 0114"}],
    "print": {"sides": "double", "size": "sg"},
    "back": {"heading": "Cool homes, honest quotes", "lines": ["Servicing · Chemical wash · Installation · Gas top-up", "HDB, condo & landed · Same-week appointments"], "qr": []},
    "links": [{"label": "Book a visit", "icon": "calendar", "url": "https://breezeway.example/book"}],
    "design": {"themes": ["midnight", "gradient", "paper"], "window_style": "clean", "grid": False},
    "digital": {"theme": "midnight"},
}
florist = {
    "brand": {"name": "Orchid Lane", "contact_org": "Orchid Lane Florist", "website": "https://orchidlane.example",
              "colors": {"primary": "#BE185D", "secondary": "#15803D", "dark": "#1A0F14", "light": "#FDF6F8"}},
    "people": [{"name": "Nur Aisyah", "given_name": "Nur Aisyah", "family_name": "", "title": "Florist & Owner",
                "email": "aisyah@orchidlane.example", "phone": "+65 8000 0123"}],
    "print": {"sides": "single", "size": "sg"},
    "front": {"qr": [{"url": "contact"}, {"label": "Shop", "url": "https://orchidlane.example/shop"}],
              "extra": [{"icon": "map", "text": "7 Orchid Lane #01-02"}]},
    "links": [{"label": "Instagram", "icon": "instagram", "url": "https://orchidlane.example/instagram"},
              {"label": "Shop", "icon": "shop", "url": "https://orchidlane.example/shop"}],
    "design": {"themes": ["paper", "gradient", "midnight"], "window_style": "clean"},
    "digital": {"theme": "midnight"},
}
ex = R / "namecard-kit" / "examples"
(ex / "sg-coffee").mkdir(parents=True, exist_ok=True)
(ex / "sg-coffee" / "card.config.json").write_text(json.dumps(cafe, indent=2, ensure_ascii=False) + "\n")
(ex / "brand-swap").mkdir(exist_ok=True)
(ex / "brand-swap" / "aircon.json").write_text(json.dumps(aircon, indent=2, ensure_ascii=False) + "\n")
(ex / "brand-swap" / "florist.json").write_text(json.dumps(florist, indent=2, ensure_ascii=False) + "\n")
print("demo configs written for", b["name"])
