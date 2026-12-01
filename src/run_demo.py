from shipment_images import InfraiClient, ProofOfDelivery, ShipmentEvent, ShipmentRequest, process_shipment


DEMO_IMAGE = {
    "base64": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk"
    "YAAAAAYAAjCB0C8AAAAASUVORK5CYII="
}


def main() -> None:
    request = ShipmentRequest(
        shipment_id="SHP-2048",
        event=ShipmentEvent("SHP-2048", "delivered", "2026-10-25T09:00:00Z"),
        proof=ProofOfDelivery("proof/pod-front.jpg", DEMO_IMAGE, "pod-front.jpg"),
    )
    result = process_shipment(InfraiClient.from_environment(), "shipment-proof", request)
    print(result)


if __name__ == "__main__":
    main()
