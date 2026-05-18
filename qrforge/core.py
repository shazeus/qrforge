"""Core QR code generation and rendering logic."""

import io
import os
import json
from pathlib import Path
from typing import Optional
import qrcode
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.colormasks import SolidFillColorMask
from qrcode.image.styles.moduledrawers import RoundedModuleDrawer, CircleModuleDrawer, SquareModuleDrawer
from PIL import Image, ImageColor

HISTORY_FILE = Path.home() / ".qrforge" / "history.json"

ERROR_LEVELS = {
    "L": qrcode.constants.ERROR_CORRECT_L,
    "M": qrcode.constants.ERROR_CORRECT_M,
    "Q": qrcode.constants.ERROR_CORRECT_Q,
    "H": qrcode.constants.ERROR_CORRECT_H,
}

DRAWERS = {
    "square": SquareModuleDrawer,
    "rounded": RoundedModuleDrawer,
    "circle": CircleModuleDrawer,
}


def make_qr(data: str, error: str = "M", box_size: int = 10, border: int = 4) -> qrcode.QRCode:
    qr = qrcode.QRCode(
        error_correction=ERROR_LEVELS.get(error.upper(), qrcode.constants.ERROR_CORRECT_M),
        box_size=box_size,
        border=border,
    )
    qr.add_data(data)
    qr.make(fit=True)
    return qr


def qr_to_terminal(data: str, invert: bool = False) -> str:
    """Render QR code as unicode block characters for terminal display."""
    qr = make_qr(data, box_size=1, border=2)
    matrix = qr.get_matrix()

    lines = []
    # Process two rows at a time using half-block unicode
    for y in range(0, len(matrix) - 1, 2):
        line = ""
        for x in range(len(matrix[y])):
            top = matrix[y][x]
            bot = matrix[y + 1][x] if y + 1 < len(matrix) else False
            if invert:
                top, bot = not top, not bot
            if top and bot:
                line += "█"
            elif top and not bot:
                line += "▀"
            elif not top and bot:
                line += "▄"
            else:
                line += " "
        lines.append(line)

    # Handle last row if odd
    if len(matrix) % 2 == 1:
        line = ""
        for x in range(len(matrix[-1])):
            cell = matrix[-1][x]
            if invert:
                cell = not cell
            line += "▀" if cell else " "
        lines.append(line)

    return "\n".join(lines)


def save_image(data: str, output: str, style: str = "square", error: str = "M",
               fill_color: str = "black", back_color: str = "white",
               logo: Optional[str] = None):
    """Save QR code as PNG image."""
    drawer_cls = DRAWERS.get(style, SquareModuleDrawer)
    qr = make_qr(data, error=error)
    front_rgb = ImageColor.getrgb(fill_color)
    back_rgb = ImageColor.getrgb(back_color)
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    img = qr.make_image(
        image_factory=StyledPilImage,
        module_drawer=drawer_cls(),
        color_mask=SolidFillColorMask(back_color=back_rgb, front_color=front_rgb),
    ).convert("RGB")

    if logo and os.path.exists(logo):
        img = img.convert("RGB")
        logo_img = Image.open(logo).convert("RGBA")
        img_w, img_h = img.size
        logo_size = img_w // 4
        logo_img = logo_img.resize((logo_size, logo_size), Image.LANCZOS)
        pos = ((img_w - logo_size) // 2, (img_h - logo_size) // 2)
        img.paste(logo_img, pos, logo_img)

    img.save(output_path)


def wifi_data(ssid: str, password: str, security: str = "WPA", hidden: bool = False) -> str:
    hidden_str = "true" if hidden else "false"
    return f"WIFI:T:{security};S:{ssid};P:{password};H:{hidden_str};;"


def contact_data(name: str, phone: str = "", email: str = "", org: str = "",
                 url: str = "", address: str = "") -> str:
    lines = ["BEGIN:VCARD", "VERSION:3.0", f"FN:{name}"]
    if phone:
        lines.append(f"TEL:{phone}")
    if email:
        lines.append(f"EMAIL:{email}")
    if org:
        lines.append(f"ORG:{org}")
    if url:
        lines.append(f"URL:{url}")
    if address:
        lines.append(f"ADR:;;{address};;;;")
    lines.append("END:VCARD")
    return "\n".join(lines)


def email_data(to: str, subject: str = "", body: str = "") -> str:
    parts = [f"mailto:{to}"]
    params = []
    if subject:
        params.append(f"subject={subject}")
    if body:
        params.append(f"body={body}")
    if params:
        parts.append("?" + "&".join(params))
    return "".join(parts)


def sms_data(number: str, message: str = "") -> str:
    if message:
        return f"sms:{number}?body={message}"
    return f"sms:{number}"


def geo_data(lat: float, lon: float, query: str = "") -> str:
    if query:
        return f"geo:{lat},{lon}?q={query}"
    return f"geo:{lat},{lon}"


def add_to_history(label: str, data: str, kind: str):
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    history = load_history()
    entry = {"label": label, "data": data, "type": kind}
    history = [e for e in history if e.get("label") != label]
    history.insert(0, entry)
    history = history[:50]  # keep last 50
    HISTORY_FILE.write_text(json.dumps(history, indent=2))


def load_history() -> list:
    if HISTORY_FILE.exists():
        try:
            return json.loads(HISTORY_FILE.read_text())
        except Exception:
            return []
    return []


def delete_from_history(label: str) -> bool:
    history = load_history()
    new = [e for e in history if e.get("label") != label]
    if len(new) == len(history):
        return False
    HISTORY_FILE.write_text(json.dumps(new, indent=2))
    return True
