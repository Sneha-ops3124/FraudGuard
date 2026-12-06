from __future__ import annotations

from fastapi.testclient import TestClient

from src.api.main import app

client = TestClient(app)


def _login(email: str, password: str) -> str:
    res = client.post("/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return res.json()["access_token"]


def test_register_login_and_logout() -> None:
    reg_res = client.post(
        "/auth/register",
        json={"email": "new.analyst@fraudguard.local", "password": "StrongPassword@123", "role": "Analyst"},
    )
    assert reg_res.status_code == 201
    reg_data = reg_res.json()
    assert reg_data["role"] == "Analyst"
    token = reg_data["access_token"]

    me_res = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    assert me_res.json()["role"] == "Analyst"

    logout_res = client.post("/auth/logout", headers={"Authorization": f"Bearer {token}"})
    assert logout_res.status_code == 200

    after_logout = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert after_logout.status_code == 401


def test_rbac_on_transaction_review_and_metrics() -> None:
    viewer_token = _login("viewer@fraudguard.local", "Viewer@12345")
    admin_token = _login("admin@fraudguard.local", "Admin@12345")

    metrics_res = client.get("/metrics", headers={"Authorization": f"Bearer {viewer_token}"})
    assert metrics_res.status_code == 200
    assert "total_transactions" in metrics_res.json()

    txns_res = client.get("/transactions", headers={"Authorization": f"Bearer {viewer_token}"})
    assert txns_res.status_code == 200
    items = txns_res.json()["items"]

    if items:
        txn_id = items[0]["transaction_id"]

        # Viewer should get 403 Forbidden on review
        forbidden_res = client.post(
            f"/transactions/{txn_id}/review",
            headers={"Authorization": f"Bearer {viewer_token}"},
            json={"outcome": "LEGITIMATE", "note": "Viewer test"},
        )
        assert forbidden_res.status_code == 403

        # Admin should succeed
        ok_res = client.post(
            f"/transactions/{txn_id}/review",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"outcome": "LEGITIMATE", "note": "Admin verified"},
        )
        assert ok_res.status_code == 200
        assert ok_res.json()["transaction"]["status"] == "LEGITIMATE"


def test_rules_otp_and_psi_drift() -> None:
    token = _login("admin@fraudguard.local", "Admin@12345")
    headers = {"Authorization": f"Bearer {token}"}

    # Rule evaluation
    rule_res = client.post(
        "/rules/evaluate",
        headers=headers,
        json={
            "amount": 50000,
            "ml_score": 0.2,
            "threshold": 0.5,
            "features": {"impossible_travel": 1},
        },
    )
    assert rule_res.status_code == 200
    assert rule_res.json()["decision"] == "BLOCK"
    assert "R001" in rule_res.json()["triggered_rules"]

    # OTP flow
    otp_req = client.post(
        "/otp/request",
        headers=headers,
        json={"transaction_id": "txn_otp_test_1", "user_id": "user_0001"},
    )
    assert otp_req.status_code == 200
    otp_code = otp_req.json()["otp_code"]

    otp_verify = client.post(
        "/otp/verify",
        headers=headers,
        json={"transaction_id": "txn_otp_test_1", "code": otp_code},
    )
    assert otp_verify.status_code == 200
    assert otp_verify.json()["valid"] is True

    # PSI drift monitoring
    drift_res = client.get("/monitoring/drift", headers=headers)
    assert drift_res.status_code == 200
    assert "features" in drift_res.json()
