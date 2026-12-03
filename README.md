# Steam Screenshots: Data

This repository contains Steam store **screenshots** downloaded with the tool provided in the [`download-steam-banners`](https://github.com/woctezuma/download-steam-banners) repository (also available as [a Google Colab notebook][download_steam_banners]).
[![Open In Colab][colab-badge]][download_steam_banners]

## Dataset Overview

| Property | Value |
|----------|-------|
| Total images | 33,489 |
| App ID range | 10 – 1,064,000 |
| Format | JPEG |
| Source | Steam store (`screenshot_0_thumbnail` CDN asset) |

## Data Schema

Each file is named after its **Steam App ID**:

```
screenshot_0_thumbnail/<appid>.jpg
```

- `<appid>` is the numeric Steam application identifier (e.g., `1000000.jpg` → [SteamDB](https://steamdb.info/app/1000000/)).
- One screenshot per app (the first/thumbnail store screenshot).

## Image Specifications

- **Original** (in [`screenshot_0_thumbnail/`](screenshot_0_thumbnail/)): inconsistent resolution, at most 600×338 pixels.
- **Processed** (128×128): center-cropped and resized, available in [`screenshots/128x128.zip`](https://drive.google.com/open?id=1YLhdwgnhyP-eC4gHOmTsmuiUSr0XN5XJ).

## Usage Example

```python
from PIL import Image

img = Image.open("screenshot_0_thumbnail/1000000.jpg")
print(img.size)  # e.g. (600, 338)
```

```python
import os

app_ids = [int(f.replace(".jpg", "")) for f in os.listdir("screenshot_0_thumbnail")]
print(len(app_ids), "screenshots available")
```

## Store Banners

Steam **banners** are hosted in the companion repository [`download-steam-banners-data`](https://github.com/woctezuma/download-steam-banners-data):
- original images (460×215 resolution, with a few exceptions),
- resized images (128×128 resolution).

## References

- [Steam Store/Library Asset Specs][steam-asset-specs]
- [Steam Points Shop Item Specs][points-shop-specs]

<!-- Definitions -->

[download_steam_banners]: <https://colab.research.google.com/github/woctezuma/google-colab/blob/master/download_steam_banners.ipynb>

[colab-badge]: <https://colab.research.google.com/assets/colab-badge.svg>

[steam-asset-specs]: <https://partner.steamgames.com/doc/store/assets>
[points-shop-specs]: <https://partner.steamgames.com/doc/marketing/pointsshopitems>
