"""BluePixel Python client."""

import base64
import json
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional

import requests


DEFAULT_API = "https://api.bluepixel.vivo.com/v1"


@dataclass
class EditResult:
    """Result of an image edit operation."""
    status: str
    output_url: Optional[str] = None
    output_bytes: Optional[bytes] = None
    metadata: dict = field(default_factory=dict)

    def save(self, path: str) -> str:
        """Save the edited image to a file."""
        p = Path(path)
        if self.output_bytes:
            p.write_bytes(self.output_bytes)
        elif self.output_url:
            r = requests.get(self.output_url, timeout=120)
            r.raise_for_status()
            p.write_bytes(r.content)
        else:
            raise RuntimeError("No output data available")
        return str(p)


class BluePixelClient:
    """Client for the BluePixel AI editing API."""

    def __init__(self, api_endpoint: str = None, token: str = None):
        self.api_endpoint = (api_endpoint or DEFAULT_API).rstrip("/")
        self.token = token
        self._session = requests.Session()
        if self.token:
            self._session.headers["Authorization"] = f"Bearer {self.token}"

    def edit(
        self,
        image: str,
        prompt: str,
        resolution: str = "4k",
        preserve_pixels: bool = True,
        model: str = "bluepixel-v1",
        output_format: str = "png",
    ) -> EditResult:
        """
        Edit an image with a natural language prompt.

        Args:
            image: Path to the input image
            prompt: Natural language edit instruction
            resolution: Output resolution (1080p, 4k, 8k)
            preserve_pixels: Keep untouched areas byte-identical
            model: AI model to use
            output_format: Output format (png, jpg, webp)

        Returns:
            EditResult with status and output data
        """
        image_path = Path(image)
        if not image_path.exists():
            raise FileNotFoundError(f"Image not found: {image}")

        image_b64 = base64.b64encode(image_path.read_bytes()).decode()

        resp = self._session.post(
            f"{self.api_endpoint}/edit",
            json={
                "image": image_b64,
                "prompt": prompt,
                "resolution": resolution,
                "preserve_pixels": preserve_pixels,
                "model": model,
                "output_format": output_format,
            },
            timeout=120,
        )
        resp.raise_for_status()
        data = resp.json()

        output_bytes = None
        if data.get("output_url"):
            dl = requests.get(data["output_url"], timeout=120)
            dl.raise_for_status()
            output_bytes = dl.content

        return EditResult(
            status=data.get("status", "completed"),
            output_url=data.get("output_url"),
            output_bytes=output_bytes,
            metadata=data.get("metadata", {}),
        )

    def models(self) -> list:
        """List available AI models."""
        resp = self._session.get(f"{self.api_endpoint}/models", timeout=30)
        resp.raise_for_status()
        return resp.json().get("models", [])
