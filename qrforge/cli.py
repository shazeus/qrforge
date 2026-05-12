"""CLI interface for qrforge."""

import sys
import os
import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box
from rich.columns import Columns

from qrforge import __version__
from qrforge import core

console = Console()


def version_callback(ctx, param, value):
    if value:
        console.print(f"[bold cyan]qrforge[/] v{__version__}")
        raise SystemExit(0)


@click.group()
@click.option("--version", is_flag=True, is_eager=True, expose_value=False,
              callback=version_callback, help="Show version and exit.")
def cli():
    """[bold cyan]qrforge[/] — QR code generator and manager.

    Generate QR codes for URLs, WiFi, contacts, SMS, email, and more.
    Save them as PNG images or display directly in your terminal.
    """
    pass


# ──────────────────────────────────────────────
# CREATE
# ──────────────────────────────────────────────

@cli.command()
@click.argument("data")
@click.option("-o", "--output", default=None, help="Save as PNG file (e.g. qr.png).")
@click.option("-s", "--style", default="square",
              type=click.Choice(["square", "rounded", "circle"], case_sensitive=False),
              help="Module shape style.")
@click.option("-e", "--error", default="M",
              type=click.Choice(["L", "M", "Q", "H"], case_sensitive=False),
              help="Error correction level (L/M/Q/H).")
@click.option("--fill", default="black", help="Foreground color (default: black).")
@click.option("--bg", default="white", help="Background color (default: white).")
@click.option("--logo", default=None, help="Path to logo image to embed.")
@click.option("--label", default=None, help="Label to save in history.")
@click.option("--invert", is_flag=True, help="Invert terminal display colors.")
def create(data, output, style, error, fill, bg, logo, label, invert):
    """Generate a QR code from any text or URL.

    \b
    Examples:
      qrforge create "https://github.com"
      qrforge create "Hello World" -o hello.png
      qrforge create "https://example.com" -o qr.png --style rounded --fill navy
    """
    try:
        if output:
            core.save_image(data, output, style=style, error=error,
                            fill_color=fill, back_color=bg, logo=logo)
            console.print(Panel(
                f"[green]✓[/] Saved to [bold]{output}[/]\n"
                f"  Data:  [cyan]{data[:80]}{'...' if len(data) > 80 else ''}[/]\n"
                f"  Style: [yellow]{style}[/]  Error: [yellow]{error}[/]",
                title="[bold cyan]QR Code Saved[/]",
                border_style="cyan",
            ))
        else:
            terminal_qr = core.qr_to_terminal(data, invert=invert)
            console.print()
            console.print(Panel(
                Text(terminal_qr, style="bold white on black" if not invert else "bold black on white"),
                title=f"[bold cyan]QR Code[/]",
                subtitle=f"[dim]{data[:60]}{'...' if len(data) > 60 else ''}[/]",
                border_style="cyan",
                padding=(0, 1),
            ))

        if label:
            core.add_to_history(label, data, "text")
            console.print(f"[dim]Saved to history as '[bold]{label}[/]'[/]")

    except Exception as e:
        console.print(f"[red]Error:[/] {e}", err=True)
        sys.exit(1)


# ──────────────────────────────────────────────
# WIFI
# ──────────────────────────────────────────────

@cli.command()
@click.option("-s", "--ssid", required=True, prompt="Network name (SSID)", help="WiFi network name.")
@click.option("-p", "--password", default="", prompt="Password (leave blank if open)",
              hide_input=True, help="WiFi password.")
@click.option("-t", "--security", default="WPA",
              type=click.Choice(["WPA", "WEP", "nopass"], case_sensitive=False),
              help="Security type.")
@click.option("--hidden", is_flag=True, help="Mark network as hidden.")
@click.option("-o", "--output", default=None, help="Save as PNG file.")
@click.option("--label", default=None, help="Label to save in history.")
def wifi(ssid, password, security, hidden, output, label):
    """Generate a QR code for WiFi network login.

    \b
    Examples:
      qrforge wifi --ssid MyWifi --password secret123
      qrforge wifi -s HomeNet -p pass --security WPA -o wifi.png
    """
    data = core.wifi_data(ssid, password, security.upper(), hidden)
    try:
        if output:
            core.save_image(data, output)
            console.print(Panel(
                f"[green]✓[/] WiFi QR saved to [bold]{output}[/]\n"
                f"  SSID:     [cyan]{ssid}[/]\n"
                f"  Security: [yellow]{security.upper()}[/]\n"
                f"  Hidden:   [yellow]{hidden}[/]",
                title="[bold cyan]WiFi QR Code[/]",
                border_style="cyan",
            ))
        else:
            terminal_qr = core.qr_to_terminal(data)
            console.print()
            console.print(Panel(
                Text(terminal_qr, style="bold white on black"),
                title="[bold cyan]WiFi QR Code[/]",
                subtitle=f"[dim]SSID: {ssid}[/]",
                border_style="cyan",
                padding=(0, 1),
            ))

        if label:
            core.add_to_history(label, data, "wifi")
            console.print(f"[dim]Saved to history as '[bold]{label}[/]'[/]")

    except Exception as e:
        console.print(f"[red]Error:[/] {e}", err=True)
        sys.exit(1)


# ──────────────────────────────────────────────
# CONTACT
# ──────────────────────────────────────────────

@cli.command()
@click.option("-n", "--name", required=True, prompt="Full name", help="Contact full name.")
@click.option("--phone", default="", prompt="Phone (optional)", help="Phone number.")
@click.option("--email", default="", prompt="Email (optional)", help="Email address.")
@click.option("--org", default="", help="Organization/company.")
@click.option("--url", default="", help="Website URL.")
@click.option("--address", default="", help="Postal address.")
@click.option("-o", "--output", default=None, help="Save as PNG file.")
@click.option("--label", default=None, help="Label to save in history.")
def contact(name, phone, email, org, url, address, output, label):
    """Generate a vCard QR code for a contact.

    \b
    Examples:
      qrforge contact --name "Jane Doe" --phone "+1234567890" --email jane@example.com
      qrforge contact -n "John Smith" --org "Acme Inc" -o contact.png
    """
    data = core.contact_data(name, phone, email, org, url, address)
    try:
        if output:
            core.save_image(data, output)
            console.print(Panel(
                f"[green]✓[/] Contact QR saved to [bold]{output}[/]\n"
                f"  Name:  [cyan]{name}[/]\n"
                f"  Phone: [yellow]{phone or '—'}[/]\n"
                f"  Email: [yellow]{email or '—'}[/]",
                title="[bold cyan]Contact QR Code[/]",
                border_style="cyan",
            ))
        else:
            terminal_qr = core.qr_to_terminal(data)
            console.print()
            console.print(Panel(
                Text(terminal_qr, style="bold white on black"),
                title="[bold cyan]Contact QR Code[/]",
                subtitle=f"[dim]{name}[/]",
                border_style="cyan",
                padding=(0, 1),
            ))

        if label:
            core.add_to_history(label, data, "contact")
            console.print(f"[dim]Saved to history as '[bold]{label}[/]'[/]")

    except Exception as e:
        console.print(f"[red]Error:[/] {e}", err=True)
        sys.exit(1)


# ──────────────────────────────────────────────
# EMAIL
# ──────────────────────────────────────────────

@cli.command()
@click.argument("to")
@click.option("-s", "--subject", default="", help="Email subject.")
@click.option("-b", "--body", default="", help="Email body text.")
@click.option("-o", "--output", default=None, help="Save as PNG file.")
@click.option("--label", default=None, help="Label to save in history.")
def email(to, subject, body, output, label):
    """Generate a QR code that opens an email composer.

    \b
    Examples:
      qrforge email hello@example.com
      qrforge email hello@example.com -s "Hi there" -b "Just saying hi"
      qrforge email contact@me.com -o email.png
    """
    data = core.email_data(to, subject, body)
    try:
        if output:
            core.save_image(data, output)
            console.print(Panel(
                f"[green]✓[/] Email QR saved to [bold]{output}[/]\n"
                f"  To:      [cyan]{to}[/]\n"
                f"  Subject: [yellow]{subject or '—'}[/]",
                title="[bold cyan]Email QR Code[/]",
                border_style="cyan",
            ))
        else:
            terminal_qr = core.qr_to_terminal(data)
            console.print()
            console.print(Panel(
                Text(terminal_qr, style="bold white on black"),
                title="[bold cyan]Email QR Code[/]",
                subtitle=f"[dim]To: {to}[/]",
                border_style="cyan",
                padding=(0, 1),
            ))

        if label:
            core.add_to_history(label, data, "email")
            console.print(f"[dim]Saved to history as '[bold]{label}[/]'[/]")

    except Exception as e:
        console.print(f"[red]Error:[/] {e}", err=True)
        sys.exit(1)


# ──────────────────────────────────────────────
# SMS
# ──────────────────────────────────────────────

@cli.command()
@click.argument("number")
@click.option("-m", "--message", default="", help="Pre-filled SMS message.")
@click.option("-o", "--output", default=None, help="Save as PNG file.")
@click.option("--label", default=None, help="Label to save in history.")
def sms(number, message, output, label):
    """Generate a QR code that opens an SMS composer.

    \b
    Examples:
      qrforge sms +1234567890
      qrforge sms +1234567890 -m "Hey, call me back"
    """
    data = core.sms_data(number, message)
    try:
        if output:
            core.save_image(data, output)
            console.print(Panel(
                f"[green]✓[/] SMS QR saved to [bold]{output}[/]\n"
                f"  To:      [cyan]{number}[/]\n"
                f"  Message: [yellow]{message[:60] or '—'}[/]",
                title="[bold cyan]SMS QR Code[/]",
                border_style="cyan",
            ))
        else:
            terminal_qr = core.qr_to_terminal(data)
            console.print()
            console.print(Panel(
                Text(terminal_qr, style="bold white on black"),
                title="[bold cyan]SMS QR Code[/]",
                subtitle=f"[dim]To: {number}[/]",
                border_style="cyan",
                padding=(0, 1),
            ))

        if label:
            core.add_to_history(label, data, "sms")
            console.print(f"[dim]Saved to history as '[bold]{label}[/]'[/]")

    except Exception as e:
        console.print(f"[red]Error:[/] {e}", err=True)
        sys.exit(1)


# ──────────────────────────────────────────────
# GEO
# ──────────────────────────────────────────────

@cli.command()
@click.argument("lat", type=float)
@click.argument("lon", type=float)
@click.option("-q", "--query", default="", help="Location label/query string.")
@click.option("-o", "--output", default=None, help="Save as PNG file.")
@click.option("--label", default=None, help="Label to save in history.")
def geo(lat, lon, query, output, label):
    """Generate a QR code for a geographic location.

    \b
    Examples:
      qrforge geo 48.8584 2.2945
      qrforge geo 48.8584 2.2945 -q "Eiffel Tower" -o paris.png
    """
    data = core.geo_data(lat, lon, query)
    try:
        if output:
            core.save_image(data, output)
            console.print(Panel(
                f"[green]✓[/] Geo QR saved to [bold]{output}[/]\n"
                f"  Lat: [cyan]{lat}[/]  Lon: [cyan]{lon}[/]\n"
                f"  Label: [yellow]{query or '—'}[/]",
                title="[bold cyan]Geo QR Code[/]",
                border_style="cyan",
            ))
        else:
            terminal_qr = core.qr_to_terminal(data)
            console.print()
            console.print(Panel(
                Text(terminal_qr, style="bold white on black"),
                title="[bold cyan]Geo QR Code[/]",
                subtitle=f"[dim]{lat}, {lon}[/]",
                border_style="cyan",
                padding=(0, 1),
            ))

        if label:
            core.add_to_history(label, data, "geo")
            console.print(f"[dim]Saved to history as '[bold]{label}[/]'[/]")

    except Exception as e:
        console.print(f"[red]Error:[/] {e}", err=True)
        sys.exit(1)


# ──────────────────────────────────────────────
# BATCH
# ──────────────────────────────────────────────

@cli.command()
@click.argument("input_file", type=click.Path(exists=True))
@click.option("-d", "--outdir", default=".", help="Output directory for PNG files.")
@click.option("--style", default="square",
              type=click.Choice(["square", "rounded", "circle"], case_sensitive=False),
              help="Module shape style.")
def batch(input_file, outdir, style):
    """Generate multiple QR codes from a text file (one entry per line).

    Each line: label<TAB>data  (or just data — filename is auto-numbered).

    \b
    Examples:
      qrforge batch links.txt -d ./qr-codes
      qrforge batch urls.txt --style rounded
    """
    os.makedirs(outdir, exist_ok=True)
    lines = open(input_file).read().splitlines()
    lines = [l for l in lines if l.strip() and not l.startswith("#")]

    table = Table(title="Batch QR Generation", box=box.ROUNDED, border_style="cyan")
    table.add_column("#", style="dim", width=4)
    table.add_column("Label", style="cyan")
    table.add_column("Data", style="white", max_width=50)
    table.add_column("Output", style="green")
    table.add_column("Status", style="bold")

    from rich.progress import track

    results = []
    for i, line in enumerate(lines, 1):
        parts = line.split("\t", 1)
        if len(parts) == 2:
            label, data = parts
        else:
            label = f"qr_{i:03d}"
            data = parts[0]

        safe_label = "".join(c if c.isalnum() or c in "-_" else "_" for c in label)
        outpath = os.path.join(outdir, f"{safe_label}.png")
        try:
            core.save_image(data, outpath, style=style)
            results.append((i, label, data, outpath, "[green]✓ OK[/]"))
        except Exception as e:
            results.append((i, label, data, outpath, f"[red]✗ {e}[/]"))

    for i, label, data, outpath, status in results:
        short_data = data[:50] + ("..." if len(data) > 50 else "")
        table.add_row(str(i), label, short_data, os.path.basename(outpath), status)

    console.print()
    console.print(table)
    ok = sum(1 for *_, s in results if "OK" in s)
    console.print(f"\n[bold]Done:[/] {ok}/{len(results)} generated in [cyan]{outdir}[/]")


# ──────────────────────────────────────────────
# HISTORY
# ──────────────────────────────────────────────

@cli.command()
@click.option("--show", default=None, help="Show QR for a saved label.")
@click.option("--delete", default=None, help="Delete a saved entry by label.")
@click.option("--clear", is_flag=True, help="Clear all history.")
@click.option("-o", "--output", default=None, help="Save shown QR as PNG.")
def history(show, delete, clear, output):
    """View and manage saved QR code history.

    \b
    Examples:
      qrforge history
      qrforge history --show github
      qrforge history --delete github
      qrforge history --clear
    """
    if clear:
        if core.HISTORY_FILE.exists():
            core.HISTORY_FILE.unlink()
        console.print("[green]✓[/] History cleared.")
        return

    if delete:
        if core.delete_from_history(delete):
            console.print(f"[green]✓[/] Deleted '[bold]{delete}[/]' from history.")
        else:
            console.print(f"[red]Not found:[/] '[bold]{delete}[/]'")
        return

    entries = core.load_history()

    if show:
        entry = next((e for e in entries if e["label"] == show), None)
        if not entry:
            console.print(f"[red]Not found:[/] '[bold]{show}[/]'")
            sys.exit(1)
        data = entry["data"]
        if output:
            core.save_image(data, output)
            console.print(f"[green]✓[/] Saved to [bold]{output}[/]")
        else:
            terminal_qr = core.qr_to_terminal(data)
            console.print()
            console.print(Panel(
                Text(terminal_qr, style="bold white on black"),
                title=f"[bold cyan]{show}[/]",
                subtitle=f"[dim]{entry['type']}[/]",
                border_style="cyan",
                padding=(0, 1),
            ))
        return

    if not entries:
        console.print("[dim]No history yet. Use [bold]--label[/] when generating QR codes.[/]")
        return

    table = Table(title="QR Code History", box=box.ROUNDED, border_style="cyan")
    table.add_column("Label", style="bold cyan")
    table.add_column("Type", style="yellow")
    table.add_column("Data", style="white", max_width=60)

    for e in entries:
        data_preview = e["data"][:60] + ("..." if len(e["data"]) > 60 else "")
        table.add_row(e["label"], e["type"], data_preview)

    console.print()
    console.print(table)
    console.print(f"\n[dim]Use [bold]qrforge history --show <label>[/] to display a saved QR code.[/]")


# ──────────────────────────────────────────────
# INFO / STYLES
# ──────────────────────────────────────────────

@cli.command()
def styles():
    """List available QR code styles and error correction levels."""
    console.print()
    console.print(Panel(
        "[bold]Module Styles[/]\n"
        "  [cyan]square[/]   — Classic square modules (default)\n"
        "  [cyan]rounded[/]  — Rounded square modules\n"
        "  [cyan]circle[/]   — Circular modules\n\n"
        "[bold]Error Correction Levels[/]\n"
        "  [yellow]L[/]  — ~7% data recovery\n"
        "  [yellow]M[/]  — ~15% data recovery (default)\n"
        "  [yellow]Q[/]  — ~25% data recovery\n"
        "  [yellow]H[/]  — ~30% data recovery (best for logos)\n\n"
        "[bold]Color Tips[/]\n"
        "  Use any CSS color name or hex code: [green]navy[/], [green]#ff5733[/], [green]darkgreen[/]\n"
        "  Always ensure high contrast between fill and background.",
        title="[bold cyan]qrforge styles[/]",
        border_style="cyan",
    ))
