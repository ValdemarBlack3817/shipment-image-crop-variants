from src.shipment_images import ProofOfDelivery, ShipmentEvent, ShipmentRequest, crop_proof_variants


def test_proof_gets_the_three_delivery_ratios():
    request = ShipmentRequest(
        shipment_id="SHP-7",
        event=ShipmentEvent("SHP-7", "delivered", "2026-10-25T09:00:00Z"),
        proof=ProofOfDelivery("pod.jpg", "pod.jpg", "pod.jpg"),
    )

    plan = crop_proof_variants(request)

    assert {name: item["aspect"] for name, item in plan.items()} == {
        "square": "1:1",
        "portrait": "4:5",
        "wide": "16:9",
    }

