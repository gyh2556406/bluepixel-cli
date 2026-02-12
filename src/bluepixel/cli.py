"""BluePixel CLI — edit images with natural language."""

import json
import sys
from pathlib import Path

import click

from bluepixel import __version__
from bluepixel.client import BluePixelClient


@click.group()
@click.version_option(__version__, prog_name="bluepixel")
def main():
    """BluePixel AI Image/Video Editor — by vivo Image Group."""
    pass


@main.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.option("--prompt", "-p", required=True, help="Natural language edit instruction")
@click.option("--output", "-o", default=None, help="Output file path")
@click.option("--resolution", "-r", default="4k", type=click.Choice(["1080p", "4k", "8k"]))
@click.option("--model", "-m", default="bluepixel-v1",
              type=click.Choice(["bluepixel-v1", "bluepixel-pro", "bluepixel-fast"]))
@click.option("--preserve-pixels/--no-preserve-pixels", default=True)
@click.option("--api", default=None, help="API endpoint override")
@click.option("--token", default=None, help="Auth token")
def edit(input_path, prompt, output, resolution, model, preserve_pixels, api, token):
    """Edit an image with a natural language prompt."""
    if output is None:
        p = Path(input_path)
        output = str(p.parent / f"{p.stem}_edited{p.suffix}")

    client = BluePixelClient(api_endpoint=api, token=token)

    try:
        click.echo(f"🎨 Editing with BluePixel ({model})...")
        click.echo(f"   Prompt: {prompt}")
        click.echo(f"   Resolution: {resolution}")

        result = client.edit(
            image=input_path,
            prompt=prompt,
            resolution=resolution,
            preserve_pixels=preserve_pixels,
            model=model,
        )
        result.save(output)

        click.echo(f"✅ Saved to: {output}")
        click.echo(json.dumps(result.metadata, indent=2))

    except FileNotFoundError as e:
        click.echo(f"❌ {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)


@main.command()
@click.option("--api", default=None, help="API endpoint override")
@click.option("--token", default=None, help="Auth token")
def models(api, token):
    """List available AI models."""
    client = BluePixelClient(api_endpoint=api, token=token)
    try:
        model_list = client.models()
        for m in model_list:
            click.echo(f"  {m['id']:20s} {m.get('name', '')} (max: {m.get('resolution_max', 'N/A')})")
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)


@main.group()
def auth():
    """Authentication commands."""
    pass


@auth.command()
def login():
    """Authenticate with Google OAuth."""
    click.echo("🔐 Opening browser for Google OAuth...")
    click.echo("   (OAuth flow not yet implemented in demo)")
    click.echo("   Set --token manually or configure ~/.bluepixel/config.yaml")


if __name__ == "__main__":
    main()
