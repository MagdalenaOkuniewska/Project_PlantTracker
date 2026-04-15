from app.models import User, Plant, Watering
from app import db
from datetime import date


def create_user(app):
    """Helper - creates a test user and returns it."""
    user = User(username='testuser', email='test@test.com')
    user.set_password('password123')
    db.session.add(user)
    db.session.commit()
    return user


def login(client):
    """Helper - logs in as test user."""
    client.post('/login', data={
        'email': 'test@test.com',
        'password': 'password123'
    })


def create_plant(user, owned=True):
    """Helper - creates a sample plant."""
    plant = Plant(common_name='Monstera', latin_name='Monstera deliciosa', conditions='medium')
    plant.already_owned = owned
    plant.user_id = user.id
    db.session.add(plant)
    db.session.commit()
    return plant



def test_register_page_loads(app):
    client = app.test_client()
    response = client.get('/register')
    assert response.status_code == 200


def test_login_page_loads(app):
    client = app.test_client()
    response = client.get('/login')
    assert response.status_code == 200


def test_register_new_user(app):
    client = app.test_client()
    response = client.post('/register', data={
        'username': 'newuser',
        'email': 'new@test.com',
        'password': 'password123'
    }, follow_redirects=True)
    assert response.status_code == 200


def test_register_duplicate_email(app):
    client = app.test_client()
    create_user(app)
    response = client.post('/register', data={
        'username': 'other',
        'email': 'test@test.com',
        'password': 'password123'
    }, follow_redirects=True)
    assert b'Email already registered' in response.data


def test_login_valid(app):
    client = app.test_client()
    create_user(app)
    response = client.post('/login', data={
        'email': 'test@test.com',
        'password': 'password123'
    }, follow_redirects=True)
    assert response.status_code == 200


def test_login_invalid_password(app):
    client = app.test_client()
    create_user(app)
    response = client.post('/login', data={
        'email': 'test@test.com',
        'password': 'wrong'
    }, follow_redirects=True)
    assert b'Invalid email or password' in response.data


def test_protected_page_requires_login(app):
    client = app.test_client()
    response = client.get('/plants/my', follow_redirects=True)
    assert b'Log in' in response.data




def test_my_plants_page(app):
    client = app.test_client()
    create_user(app)
    login(client)
    response = client.get('/plants/my')
    assert response.status_code == 200
    assert b'My Plants' in response.data


def test_my_plants_shows_owned(app):
    client = app.test_client()
    user = create_user(app)
    login(client)
    create_plant(user, owned=True)
    response = client.get('/plants/my')
    assert b'Monstera' in response.data


def test_my_plants_search(app):
    client = app.test_client()
    user = create_user(app)
    login(client)
    create_plant(user, owned=True)
    response = client.get('/plants/my?search=Monstera')
    assert b'Monstera' in response.data


def test_my_plants_search_no_results(app):
    client = app.test_client()
    user = create_user(app)
    login(client)
    create_plant(user, owned=True)
    response = client.get('/plants/my?search=Cactus')
    assert b'Monstera' not in response.data




def test_add_plant_page(app):
    client = app.test_client()
    create_user(app)
    login(client)
    response = client.get('/plants/add')
    assert response.status_code == 200


def test_add_plant_owned(app):
    client = app.test_client()
    create_user(app)
    login(client)
    response = client.post('/plants/add', data={
        'common_name': 'Pothos',
        'latin_name': 'Epipremnum aureum',
        'conditions': ['low'],
        'already_owned': 'on'
    }, follow_redirects=True)
    assert b'Plant added!' in response.data




def test_wishlist_page(app):
    client = app.test_client()
    create_user(app)
    login(client)
    response = client.get('/wishlist')
    assert response.status_code == 200
    assert b'Wishlist' in response.data


def test_wishlist_shows_only_not_owned(app):
    client = app.test_client()
    user = create_user(app)
    login(client)

    owned = Plant(common_name='Owned Plant', latin_name='Owned', conditions='low')
    owned.already_owned = True
    owned.user_id = user.id

    wished = Plant(common_name='Wished Plant', latin_name='Wished', conditions='low')
    wished.already_owned = False
    wished.user_id = user.id

    db.session.add_all([owned, wished])
    db.session.commit()

    response = client.get('/wishlist')
    assert b'Wished Plant' in response.data
    assert b'Owned Plant' not in response.data


def test_add_to_wishlist(app):
    client = app.test_client()
    create_user(app)
    login(client)
    response = client.post('/wishlist/add', data={
        'common_name': 'Calathea',
        'latin_name': 'Calathea orbifolia',
        'conditions': ['medium'],
    }, follow_redirects=True)
    assert b'Added to wishlist!' in response.data




def test_plant_detail(app):
    client = app.test_client()
    user = create_user(app)
    login(client)
    plant = create_plant(user)
    response = client.get(f'/plants/{plant.id}')
    assert response.status_code == 200
    assert b'Monstera' in response.data


def test_plant_access_denied(app):
    client = app.test_client()
    create_user(app)
    login(client)

    other = User(username='other', email='other@test.com')
    other.set_password('pass')
    db.session.add(other)
    db.session.commit()

    plant = Plant(common_name='Secret', latin_name='Secret', conditions='low')
    plant.user_id = other.id
    plant.already_owned = True
    db.session.add(plant)
    db.session.commit()

    response = client.get(f'/plants/{plant.id}', follow_redirects=True)
    assert b'Access denied' in response.data


def test_edit_plant(app):
    client = app.test_client()
    user = create_user(app)
    login(client)
    plant = create_plant(user)
    response = client.post(f'/plants/{plant.id}/edit', data={
        'common_name': 'Updated Monstera',
        'latin_name': 'Monstera deliciosa',
        'conditions': ['high'],
        'already_owned': 'on'
    }, follow_redirects=True)
    assert b'Plant updated!' in response.data


def test_delete_plant(app):
    client = app.test_client()
    user = create_user(app)
    login(client)
    plant = create_plant(user)
    client.delete(f'/plants/{plant.id}')
    assert Plant.query.get(plant.id) is None



def test_log_watering(app):
    client = app.test_client()
    user = create_user(app)
    login(client)
    plant = create_plant(user)
    response = client.post(f'/plants/{plant.id}/water', data={
        'water_date': '2026-01-15'
    }, follow_redirects=True)
    assert b'Watering logged!' in response.data


def test_watering_shows_on_detail(app):
    client = app.test_client()
    user = create_user(app)
    login(client)
    plant = create_plant(user)

    watering = Watering(plant_id=plant.id, date=date(2026, 1, 15))
    db.session.add(watering)
    db.session.commit()

    response = client.get(f'/plants/{plant.id}')
    assert b'15/01/2026' in response.data
