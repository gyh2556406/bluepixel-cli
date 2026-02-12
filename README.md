# BluePixel CLI

Open-source AI image/video editing CLI by **vivo Image Group**.

Edit images and videos with natural language — 4K native output, pixel preservation, and seamless AI processing.

## Install

```bash
pip install bluepixel-cli
```

## Quick Start

```bash
# Edit an image
bluepixel edit photo.jpg --prompt "Remove the background" -o output.png

# Use a specific model
bluepixel edit photo.jpg --prompt "Upscale to 4K" --model bluepixel-pro -o output.png

# List available models
bluepixel models
```

## Python API

```python
from bluepixel import BluePixelClient

client = BluePixelClient()
result = client.edit(
    image="input.jpg",
    prompt="Remove the person in the background",
    resolution="4k",
    preserve_pixels=True,
)
result.save("output.jpg")
```

## Features

- 🎯 **4K Native Output** — no downscaling during AI processing
- 🔒 **Pixel Preservation** — untouched areas stay byte-identical
- 💬 **Natural Language** — just type what you want
- 🔗 **API & CLI** — use from terminal or Python code

## License

Apache 2.0
