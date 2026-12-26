import argparse
import pathlib
import urllib.request


SOURCES = {
    "general": (
        "https://drive.egovcloud.gov.bd/index.php/s/HwrCrAtDhb9K484/download",
        "nctb_general_math_2025.pdf",
    ),
    "higher": (
        "https://drive.egovcloud.gov.bd/index.php/s/iSz6xhjfGbQnu4G/download",
        "nctb_higher_math_2025.pdf",
    ),
}


def download(name, url, destination):
    print(f"{name}: downloading {url}")
    try:
        with urllib.request.urlopen(url, timeout=60) as response:
            content_type = response.headers.get_content_type()
            data = response.read()
    except Exception as exc:
        print(f"{name}: failed - {exc}")
        return False

    if content_type not in {"application/pdf", "application/octet-stream"}:
        print(f"{name}: failed - unexpected content type: {content_type}")
        return False

    if not data.startswith(b"%PDF"):
        print(f"{name}: failed - response is not a PDF")
        return False

    destination.write_bytes(data)
    print(f"{name}: saved {destination} ({len(data)} bytes)")
    return True


def main():
    parser = argparse.ArgumentParser(description="Download official NCTB mathematics PDFs.")
    parser.add_argument(
        "--output",
        type=pathlib.Path,
        default=pathlib.Path(__file__).resolve().parent.parent / "src",
    )
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    success = True
    for name, (url, filename) in SOURCES.items():
        success = download(name, url, args.output / filename) and success

    if not success:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
