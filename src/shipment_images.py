"""Typed shipment image workflow using Infrai image and storage calls."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any

BASE_URL = "https://api.infrai.cc/v1"


@dataclass(frozen=True)
class ShipmentEvent:
    shipment_id: str
    event_type: str
    occurred_at: str


@dataclass(frozen=True)
class ProofOfDelivery:
    object_key: str
    image: str
    filename: str


@dataclass(frozen=True)
class ShipmentException:
    code: str
    detail: str


@dataclass(frozen=True)
class ShipmentRequest:
    shipment_id: str
    event: ShipmentEvent
    proof: ProofOfDelivery
    exception: ShipmentException | None = None


ASPECT_RATIOS = {"square": "1:1", "portrait": "4:5", "wide": "16:9"}


def crop_proof_variants(request: ShipmentRequest) -> dict[str, dict[str, str]]:
    """Build the stable named variant plan for a proof image."""
    return {
        name: {"image": request.proof.image, "aspect": aspect}
        for name, aspect in ASPECT_RATIOS.items()
    }


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"Infrai rejected the request: {code}")
        self.code = code
        self.detail = detail
        self.status = status


class InfraiClient:
    def __init__(self, api_key: str, base_url: str = BASE_URL):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")

    @classmethod
    def from_environment(cls) -> "InfraiClient":
        api_key = os.environ.get("INFRAI_API_KEY")
        if not api_key:
            raise RuntimeError("Set INFRAI_API_KEY before running the demo")
        return cls(api_key, base_url="https://api.infrai.cc/v1")

    def post(self, path: str, body: dict[str, Any]) -> dict[str, Any]:
        payload = json.dumps(body).encode("utf-8")
        for attempt in range(4):
            request = urllib.request.Request(
                self.base_url + path,
                data=payload,
                method="POST",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
            )
            try:
                with urllib.request.urlopen(request, timeout=30) as response:
                    status = response.status
                    raw = response.read().decode("utf-8")
            except urllib.error.HTTPError as error:
                status = error.code
                raw = error.read().decode("utf-8")
                if status == 429 and attempt < 3:
                    retry_after = error.headers.get("Retry-After")
                    time.sleep(float(retry_after) if retry_after else 2**attempt)
                    continue
                if status >= 500 and attempt < 3:
                    time.sleep(2**attempt)
                    continue
            except urllib.error.URLError:
                if attempt < 3:
                    time.sleep(2**attempt)
                    continue
                raise

            envelope = json.loads(raw)
            if not envelope.get("ok"):
                error = envelope.get("error", {})
                raise InfraiError(error.get("code", "REQUEST_REJECTED"), error, status)
            if status >= 500:
                raise RuntimeError(f"Infrai transport response: {status}")
            return envelope
        raise RuntimeError("Request retry budget exhausted")

    def create_bucket(self, name: str) -> dict[str, Any]:
        return self.post("/storage/bucket/create", {"name": name})

    def smart_crop(self, image: str, aspect: str) -> dict[str, Any]:
        return self.post("/image/smart_crop", {"image": image, "aspect": aspect})

    def presign_download(self, bucket: str, key: str) -> dict[str, Any]:
        return self.post(
            f"/storage/object/presign/{bucket}/{key}",
            {"op": "get", "expires_seconds": 900},
        )


def process_shipment(client: InfraiClient, bucket: str, request: ShipmentRequest) -> dict[str, Any]:
    client.create_bucket(bucket)
    variants = {
        name: client.smart_crop(plan["image"], plan["aspect"])
        for name, plan in crop_proof_variants(request).items()
    }
    download = client.presign_download(bucket, request.proof.object_key)
    return {"shipment_id": request.shipment_id, "variants": variants, "proof_download": download}
