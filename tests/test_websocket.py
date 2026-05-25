from starlette.websockets import WebSocketDisconnect


def test_connect_to_room_with_valid_username(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        event = websocket.receive_json()

    assert event == {"type": "join", "room_id": "python", "username": "alice"}


def test_blank_username_is_rejected(client):
    try:
        with client.websocket_connect("/ws/rooms/python?username=   "):
            raise AssertionError("Connection should be rejected")
    except WebSocketDisconnect as exc:
        assert exc.code == 1008


def test_send_message_and_receive_response(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        websocket.receive_json()
        websocket.send_json({"type": "message", "text": "Hello"})
        event = websocket.receive_json()

    assert event == {"type": "message", "room_id": "python", "username": "alice", "text": "Hello"}


def test_two_clients_in_same_room_receive_same_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice:
        alice.receive_json()
        with client.websocket_connect("/ws/rooms/python?username=bob") as bob:
            alice.receive_json()
            bob.receive_json()

            alice.send_json({"type": "message", "text": "Shared"})

            alice_event = alice.receive_json()
            bob_event = bob.receive_json()

    expected = {"type": "message", "room_id": "python", "username": "alice", "text": "Shared"}
    assert alice_event == expected
    assert bob_event == expected


def test_users_from_different_rooms_are_isolated(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice:
        alice.receive_json()
        with client.websocket_connect("/ws/rooms/js?username=bob") as bob:
            bob.receive_json()
            alice.send_json({"type": "message", "text": "Python only"})

            assert alice.receive_json() == {
                "type": "message",
                "room_id": "python",
                "username": "alice",
                "text": "Python only",
            }
            users_response = client.get("/rooms/js/users")

    assert users_response.json() == {"room_id": "js", "users": ["bob"]}


def test_long_message_returns_error(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        websocket.receive_json()
        websocket.send_json({"type": "message", "text": "x" * 301})
        event = websocket.receive_json()

    assert event == {"type": "error", "detail": "Message is too long"}


def test_disconnected_user_is_removed_from_room(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        websocket.receive_json()
        assert client.get("/rooms/python/users").json() == {"room_id": "python", "users": ["alice"]}

    assert client.get("/rooms/python/users").json() == {"room_id": "python", "users": []}
