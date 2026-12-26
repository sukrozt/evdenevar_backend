import pytest


def add_item(client, room, **fields):
    response = client.post("/items/", json={"name": "Süt", "room_id": room["id"], **fields})
    assert response.status_code == 200
    return response.json()


def test_item_defaults(client, room):
    item = add_item(client, room)
    assert item["is_available"] is True
    assert item["amount"] == 1
    assert item["unit"] == "adet"


def test_item_update_and_delete(client, room):
    item = add_item(client, room)
    changes = {**item, "name": "Ayran", "best_before": "2027-01-05", "is_available": False}
    assert client.put(f"/items/{item['id']}/", json=changes).json() == changes
    assert client.get(f"/rooms/{room['id']}/items/").json() == [changes]

    assert client.delete(f"/items/{item['id']}/").json() == changes
    assert client.get("/items/").json() == []


@pytest.mark.parametrize("bad", [{"name": "  "}, {"amount": -1}, {"best_before": "yarın"}])
def test_invalid_item_is_rejected(client, room, bad):
    assert client.post("/items/", json={"name": "Süt", **bad}).status_code == 422


def test_item_needs_an_existing_room(client, room):
    assert client.post("/items/", json={"name": "Süt", "room_id": 999}).status_code == 404
    item = add_item(client, room)
    response = client.put(f"/items/{item['id']}/", json={**item, "room_id": 999})
    assert response.status_code == 404


def test_deleting_room_deletes_its_items(client, room):
    add_item(client, room)
    response = client.delete(f"/rooms/{room['id']}/")
    assert response.status_code == 200
    assert response.json() == room
    assert client.get("/items/").json() == []


def test_deleting_location_deletes_rooms_and_items(client, location, room):
    add_item(client, room)
    response = client.delete(f"/locations/{location['id']}/")
    assert response.status_code == 200
    assert response.json()["rooms"] == [room]
    assert client.get("/locations/").json() == []
    assert client.get("/items/").json() == []
    assert client.get(f"/rooms/{room['id']}/items/").status_code == 404


def test_location_names_are_unique(client, location):
    assert client.post("/locations/", json={"name": " Ev "}).status_code == 409
    other = client.post("/locations/", json={"name": "Yazlık"}).json()
    assert client.put(f"/locations/{other['id']}/", json={"name": "Ev"}).status_code == 409
    assert client.put(f"/locations/{other['id']}/", json={"name": "Yazlık"}).status_code == 200


def test_rename_room(client, room):
    response = client.put(f"/rooms/{room['id']}/", json={"name": "Kiler"})
    assert response.json()["name"] == "Kiler"


def test_unknown_ids_return_404(client):
    assert client.post("/locations/999/rooms/", json={"name": "Oda"}).status_code == 404
    for path in ("/items/999/", "/rooms/999/", "/locations/999/"):
        assert client.delete(path).status_code == 404
        assert client.put(path, json={"name": "x"}).status_code == 404
