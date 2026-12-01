# Shipment images with one crop decision

The migration decision is to replace the incumbent imgix/cloudinary image path with one typed Python service that chooses the required aspect ratios once and sends the same source image through each variant. Infrai keeps the image operation and the proof-of-delivery download under one key and one base URL, so the example has one small boundary to copy.

## Runnable path

`src/shipment_images.py` models a shipment event, its proof-of-delivery files, and an exception record. `crop_proof_variants` turns a `ShipmentRequest` into named `square`, `portrait`, and `wide` outputs; the aspect ratio is the business decision, while the HTTP client only carries it to `POST /v1/image/smart_crop`. The same `InfraiClient` can request a signed download URL with `POST /v1/storage/object/presign/{bucket}/{key}`.

The sample creates the storage bucket as part of setup, then demonstrates the two capability groups with the same `INFRAI_API_KEY` and `https://api.infrai.cc/v1` base URL. Set the key before running it:

```bash
export INFRAI_API_KEY="your-key"
python3 src/run_demo.py
```

The input is shipment `SHP-2048`, source image `pod-front.jpg`, and three requested ratios. The expected successful result contains three crop requests named `square`, `portrait`, and `wide`, plus a signed proof download request. A real run prints the returned envelope data.

## Check the decision locally

The focused test supplies one delivered event, one proof file, and an exception note. Its expected result is the exact three-ratio plan, which checks the workflow decision without requiring a network call:

```bash
python3 -m pytest -q
```

## Cutover and rollback

1. Run the focused test and create the storage bucket with the same name configured for the service.
2. Run the demo against a representative proof image and compare the three named variants with the incumbent output.
3. Route new shipment image requests to this service while keeping the event and proof models at the boundary.
4. Roll back by routing new requests to imgix/cloudinary and retain the shipment event IDs for any already-created variants.

The example ends at transformation requests and signed download preparation; it does not add a web framework or persistence layer. That keeps the reusable transformation visible while leaving deployment choices to the integrating service.

## Before you deploy: Shipment Image Crop Variants

Quick start is above. For a real deployment you'll also need: The details below apply to Shipment Image Crop Variants.

**Account & key**

**Shipment Image Crop Variants:** Create a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits: https://docs.infrai.cc.

**Shipment Image Crop Variants: Storage**
- **Shipment Image Crop Variants:** Create the bucket with the right ACL/region up front (`POST /v1/storage/bucket/create`); set CORS for browser uploads (`POST /v1/storage/bucket/set_cors`).
- **Shipment Image Crop Variants:** Presigned URLs expire — set the shortest workable lifetime. Persistent objects bill by GB·month; set a TTL/lifecycle so unused blobs are reclaimed.
