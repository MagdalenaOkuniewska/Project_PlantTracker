from app.models import User, Plant, Watering
from app import db
from datetime import date


def test_create_user(app):
    with app.app_context():
        user = User(username='anna', email='anna@test.com')
        user.set_password('secret')
        db.session.add(user)
        db.session.commit()

        assert user.id is not None
        assert user.username == 'anna'
        assert user.email == 'anna@test.com'


def test_password_hashing(app):
    with app.app_context():
        user = User(username='anna', email='anna@test.com')
        user.set_password('mypassword')

        assert user.password_hash != 'mypassword'
        assert user.check_password('mypassword') is True
        assert user.check_password('wrongpassword') is False


def test_create_plant(app):
    with app.app_context():
        user = User(username='anna', email='anna@test.com')
        user.set_password('secret')
        db.session.add(user)
        db.session.commit()

        plant = Plant(
            common_name='Pothos',
            latin_name='Epipremnum aureum',
            conditions='low'
        )
        plant.user_id = user.id
        db.session.add(plant)
        db.session.commit()

        assert plant.id is not None
        assert plant.common_name == 'Pothos'
        assert plant.already_owned is False  # default


def test_plant_belongs_to_user(app):
    with app.app_context():
        user = User(username='anna', email='anna@test.com')
        user.set_password('secret')
        db.session.add(user)
        db.session.commit()

        plant = Plant(
            common_name='Monstera',
            latin_name='Monstera deliciosa',
            conditions='medium'
        )
        plant.user_id = user.id
        db.session.add(plant)
        db.session.commit()

        assert plant.user_id == user.id
        assert len(user.plants) == 1
        assert user.plants[0].common_name == 'Monstera'


def test_multiple_conditions(app):
    with app.app_context():
        plant = Plant(
            common_name='Spider Plant',
            latin_name='Chlorophytum comosum',
            conditions='low,medium'
        )
        db.session.add(plant)
        db.session.commit()

        assert 'low' in plant.conditions
        assert 'medium' in plant.conditions


def test_create_from_json(app):
    with app.app_context():
        data = {
            'common_name': 'Cactus',
            'latin_name': 'Cactaceae',
            'conditions': 'high',
            'already_owned': True
        }
        plant = Plant.create_from_json(data)

        assert plant.common_name == 'Cactus'
        assert plant.already_owned is True


def test_create_watering(app):
    with app.app_context():
        user = User(username='anna', email='anna@test.com')
        user.set_password('secret')
        db.session.add(user)
        db.session.commit()

        plant = Plant(common_name='Monstera', latin_name='Monstera deliciosa', conditions='medium')
        plant.user_id = user.id
        db.session.add(plant)
        db.session.commit()

        watering = Watering(plant_id=plant.id, date=date(2026, 1, 15))
        db.session.add(watering)
        db.session.commit()

        assert watering.id is not None
        assert watering.date == date(2026, 1, 15)


def test_waterings_ordered_desc(app):
    with app.app_context():
        user = User(username='anna', email='anna@test.com')
        user.set_password('secret')
        db.session.add(user)
        db.session.commit()

        plant = Plant(common_name='Monstera', latin_name='Monstera deliciosa', conditions='medium')
        plant.user_id = user.id
        db.session.add(plant)
        db.session.commit()

        w1 = Watering(plant_id=plant.id, date=date(2026, 1, 10))
        w2 = Watering(plant_id=plant.id, date=date(2026, 1, 20))
        w3 = Watering(plant_id=plant.id, date=date(2026, 1, 15))
        db.session.add_all([w1, w2, w3])
        db.session.commit()

        waterings = plant.waterings
        assert waterings[0].date == date(2026, 1, 20)  # newest first
        assert waterings[1].date == date(2026, 1, 15)
        assert waterings[2].date == date(2026, 1, 10)  # oldest last
