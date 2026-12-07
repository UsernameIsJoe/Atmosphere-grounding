"""Fetch only metadata and an image filename index from the audited release ZIP.

Uses HTTP ranges; never downloads the 2.6 GB image archive wholesale. Downloaded
metadata stays outside the repository. ZIP CRCs and known metadata hashes are checked.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import time
import urllib.request
import zipfile
from pathlib import Path

ARCHIVE_URL = "https://www.dropbox.com/s/grzoiwsaeqrmc1l/place-pulse-2.0.zip?dl=1"
KNOWN = {
    "votes.tsv": "54b24e057dd6653391fbdbe4a03983bfd1479a84569bed3f17820c0ba0c1e5fd",
    "qscores.tsv": "6aa6ffc4b7888a6af4883bbf2abb0aa5d6ad03b458b49209fbaf850e4cdcb40d",
}


class RangeZip(io.RawIOBase):
    def __init__(self, url):
        self.url = url
        self.position = 0
        self.bytes_downloaded = 0
        with self.request("bytes=-65536") as response:
            self.size = int(response.headers["Content-Range"].split("/")[-1])
            self.tail = response.read()
            self.bytes_downloaded += len(self.tail)
        if self.size != 2640932754:
            raise ValueError("Release size changed; inspect before using the old audit")

    def request(self, value):
        req = urllib.request.Request(self.url, headers={"Range": value})
        for attempt in range(4):
            try:
                response = urllib.request.urlopen(req, timeout=90)
                if response.status != 206:
                    response.close()
                    raise ValueError("Server ignored range request; refusing full archive")
                return response
            except (OSError, TimeoutError):
                if attempt == 3:
                    raise
                time.sleep(attempt + 1)

    def seekable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=0):
        self.position = offset + (self.position if whence == 1 else self.size if whence == 2 else 0)
        if self.position < 0:
            raise ValueError("Negative ZIP offset")
        return self.position

    def read(self, size=-1):
        if size < 0:
            size = self.size - self.position
        size = min(size, self.size - self.position)
        if size <= 0:
            return b""
        start, stop = self.position, self.position + size
        if start >= self.size - len(self.tail):
            data = self.tail[start - (self.size - len(self.tail)):stop - (self.size - len(self.tail))]
        else:
            with self.request(f"bytes={start}-{stop - 1}") as response:
                content_range = response.headers.get("Content-Range", "")
                if not content_range.startswith(f"bytes {start}-{stop - 1}/"):
                    raise ValueError("Unexpected range response: " + content_range)
                data = response.read()
                self.bytes_downloaded += len(data)
        if len(data) != size:
            raise EOFError("Truncated ZIP range")
        self.position = stop
        return data


def fetch(output):
    output.mkdir(parents=True, exist_ok=True)
    remote = RangeZip(ARCHIVE_URL)
    manifest = {"source_url": ARCHIVE_URL, "archive_bytes": remote.size, "files": []}
    with zipfile.ZipFile(remote) as archive:
        for name in ("studies.tsv", "places.tsv", "locations.tsv", "votes.tsv", "qscores.tsv"):
            dest = output / name
            if dest.exists() and name in KNOWN and hashlib.sha256(dest.read_bytes()).hexdigest() == KNOWN[name]:
                data = dest.read_bytes()
            else:
                matches = [i for i in archive.infolist() if i.filename == name]
                if len(matches) != 1:
                    raise ValueError(f"Expected one {name}, got {len(matches)}")
                data = archive.read(matches[0])  # zipfile verifies the CRC
                digest = hashlib.sha256(data).hexdigest()
                if name in KNOWN and digest != KNOWN[name]:
                    raise ValueError("Hash mismatch for " + name)
                dest.write_bytes(data)
            manifest["files"].append({"name": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
            print("Verified", name, len(data), flush=True)
        images = []
        for item in archive.infolist():
            if not item.filename.startswith("images/") or item.is_dir():
                continue
            match = re.match(r"^images/(-?\d+(?:\.\d+)?)_(-?\d+(?:\.\d+)?)_([0-9a-f]{24})_(.+)\.[^.]+$", item.filename)
            if not match:
                raise ValueError("Unrecognized image filename " + item.filename)
            lat, lon, image_id, city = match.groups()
            images.append({"image_id": image_id, "latitude": lat, "longitude": lon, "city_filename": city,
                           "archive_path": item.filename, "image_bytes": item.file_size, "zip_crc32": f"{item.CRC:08x}"})
        with (output / "image_index.csv").open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(images[0]))
            writer.writeheader()
            writer.writerows(images)
        manifest["image_entries"] = len(images)
        manifest["downloaded_bytes"] = remote.bytes_downloaded
        manifest["image_pixels_downloaded"] = False
    (output / "fetch_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(manifest, indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    fetch(parser.parse_args().output)
