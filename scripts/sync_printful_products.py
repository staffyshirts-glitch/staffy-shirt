import json
import os
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]


def get_api_token() -> str:
    token = os.environ.get("PRINTFUL_API")
    if token:
        return token

    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            name, separator, value = line.partition("=")
            if separator and name.strip() == "PRINTFUL_API":
                value = value.strip()
                if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                    value = value[1:-1]
                if value:
                    return value

    raise SystemExit("Set PRINTFUL_API in your environment or .env.")


def fetch_products(token: str) -> list:
    products = []
    offset = 0
    total = None

    while total is None or offset < total:
        query = urlencode({"offset": offset, "limit": 100})
        request = Request(
            f"https://api.printful.com/store/products?{query}",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
            },
        )

        for attempt in range(4):
            try:
                with urlopen(request, timeout=30) as response:
                    payload = json.load(response)
                break
            except HTTPError as error:
                if error.code == 429 and attempt < 3:
                    try:
                        delay = max(
                            1,
                            int(error.headers.get("Retry-After", "2"))
                            if error.headers
                            else 2,
                        )
                    except ValueError:
                        delay = 2
                    time.sleep(delay)
                    continue
                raise SystemExit(
                    f"Printful request failed with HTTP {error.code}."
                ) from error
            except URLError as error:
                raise SystemExit(
                    f"Printful request failed: {error.reason}"
                ) from error

        if (
            not isinstance(payload, dict)
            or payload.get("code") != 200
            or not isinstance(payload.get("result"), list)
        ):
            raise SystemExit("Printful returned an unexpected products response.")

        paging = payload.get("paging")
        page_total = paging.get("total") if isinstance(paging, dict) else None
        if not isinstance(page_total, int) or isinstance(page_total, bool):
            raise SystemExit("Printful response is missing a valid paging total.")

        page = payload["result"]
        if not page and offset < page_total:
            raise SystemExit(
                "Printful returned an empty page before all products were fetched."
            )

        products.extend(page)
        offset += len(page)
        total = page_total

    return products


def save_products(products: list) -> Path:
    output = ROOT / "data" / "products.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary_output = output.with_suffix(".json.tmp")
    temporary_output.write_text(
        json.dumps(products, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    temporary_output.replace(output)
    return output


def main() -> None:
    products = fetch_products(get_api_token())
    output = save_products(products)
    print(f"Saved {len(products)} Printful products to {output.relative_to(ROOT)}.")


if __name__ == "__main__":
    main()
