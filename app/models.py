from __future__ import annotations
from . import db, ma
from marshmallow import validate, Schema, fields
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash



class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    plants = db.relationship('Plant', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Plant(db.Model):
    __tablename__ = 'plants'

    id = db.Column(db.Integer, primary_key=True)
    common_name = db.Column(db.String(80), nullable=False)
    latin_name = db.Column(db.String(80), nullable=False)
    conditions = db.Column(db.String(80), nullable=False)
    already_owned = db.Column(db.Boolean, default=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    image_path = db.Column(db.String(255))
    waterings = db.relationship('Watering', backref='plant',
                                order_by='Watering.date.desc()', lazy=True)

    def __init__(self, common_name, latin_name, conditions, already_owned=False):
        self.common_name = common_name
        self.latin_name = latin_name
        self.conditions = conditions
        self.already_owned = already_owned

    @staticmethod
    def create_from_json(json_data: dict) -> Plant:
        return Plant(
            common_name = json_data['common_name'],
            latin_name = json_data['latin_name'],
            conditions = json_data['conditions'],
            already_owned = json_data['already_owned']
        )
    
    
class Watering(db.Model):
    __tablename__ = 'waterings'
    id = db.Column(db.Integer, primary_key=True)
    plant_id = db.Column(db.Integer, db.ForeignKey('plants.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)


class PlantSchema(ma.Schema):
    id = fields.Integer(dump_only=True) 
    common_name = fields.String(required=True)
    latin_name = fields.String() 
    already_owned = fields.Boolean(required=True) 
