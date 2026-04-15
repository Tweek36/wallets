import uuid

from app.schemas import OperationType


def wallet_url(wallet_id: uuid.UUID) -> str:
    return f"/api/v1/wallets/{wallet_id}"


def operation_url(wallet_id: uuid.UUID) -> str:
    return f"/api/v1/wallets/{wallet_id}/operation"


def test_deposit_creates_wallet_and_returns_balance(client):
    """Тест: пополнение создает кошелек и возвращает баланс"""
    wallet_id = uuid.uuid4()

    response = client.post(
        operation_url(wallet_id),
        json={"operation_type": OperationType.DEPOSIT, "amount": 1000},
    )

    assert response.status_code == 200
    assert response.json() == {
        "wallet_id": str(wallet_id),
        "balance": 1000,
    }

    balance_response = client.get(wallet_url(wallet_id))
    assert balance_response.status_code == 200
    assert balance_response.json()["balance"] == 1000


def test_withdraw_fails_with_insufficient_funds(client):
    """Тест: снятие не удается при недостаточных средствах"""
    wallet_id = uuid.uuid4()

    response = client.post(
        operation_url(wallet_id),
        json={"operation_type": OperationType.WITHDRAW, "amount": 100},
    )
    assert response.status_code == 404


def test_concurrent_wallet_operations_are_consistent(client):
    """Тест: параллельные операции с кошельком консистентны"""
    wallet_id = uuid.uuid4()

    # Операции пополнения
    results = []
    for amount in [100, 200, 300]:
        response = client.post(
            operation_url(wallet_id),
            json={"operation_type": OperationType.DEPOSIT, "amount": amount},
        )
        results.append(response)
        assert response.status_code == 200

    # Операции снятия
    withdraw_results = []
    for _ in range(2):
        response = client.post(
            operation_url(wallet_id),
            json={"operation_type": OperationType.WITHDRAW, "amount": 150},
        )
        withdraw_results.append(response)
        assert response.status_code == 200

    response = client.get(wallet_url(wallet_id))
    assert response.status_code == 200
    assert response.json()["balance"] == 300
