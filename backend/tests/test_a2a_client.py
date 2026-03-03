import pytest


@pytest.mark.asyncio
async def test_agent_card_discovery(client):
    """Verify the agent card is served at the well-known URL."""
    response = await client.get("/.well-known/agent-card.json")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Calendarly"
    assert len(data["skills"]) == 3
    skill_ids = {s["id"] for s in data["skills"]}
    assert skill_ids == {"check_availability", "schedule_meeting", "cancel_meeting"}


@pytest.mark.asyncio
async def test_message_send(client):
    """Send a basic message/send JSON-RPC call and verify we get a response."""
    payload = {
        "jsonrpc": "2.0",
        "id": "1",
        "method": "message/send",
        "params": {
            "message": {
                "role": "user",
                "parts": [{"kind": "text", "text": "hello"}],
                "messageId": "test-msg-001",
            }
        },
    }
    response = await client.post("/", json=payload)
    assert response.status_code == 200
    data = response.json()
    # Should be a valid JSON-RPC response
    assert "jsonrpc" in data
    assert data["id"] == "1"
