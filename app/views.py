from flask import render_template, redirect, url_for, request, flash, jsonify, current_app
from flask_login import login_user, logout_user, login_required, current_user
from flask.views import MethodView
from datetime import datetime
from werkzeug.utils import secure_filename
import os
from .models import Plant, PlantSchema, User, Watering
from . import db

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

plant_schema = PlantSchema()
plants_schema = PlantSchema(many=True)

class RegisterView(MethodView):
    def get(self):
        return render_template('auth/register.html')

    def post(self):
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        if not username or not email or not password:
            flash('All fields are required', 'error')
            return redirect(url_for('main.register'))

        if len(username) < 3:
            flash('Username must be at least 3 characters long', 'error')
            return redirect(url_for('main.register'))

        if len(password) < 8:
            flash('Password must be at least 8 characters long', 'error')
            return redirect(url_for('main.register'))

        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return redirect(url_for('main.register'))

        if User.query.filter_by(username=username).first():
            flash('Username already taken', 'error')
            return redirect(url_for('main.register'))

        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        flash('Account created! Please log in.', 'success')
        return redirect(url_for('main.login'))


class LoginView(MethodView):
    def get(self):
        return render_template('auth/login.html')

    def post(self):
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('main.my_plants'))

        flash('Invalid email or password', 'error')
        return redirect(url_for('main.login'))


class LogoutView(MethodView):
    def get(self):
        logout_user()
        return redirect(url_for('main.login'))


class MyPlantsView(MethodView):
    decorators = [login_required] 

    def get(self): #display and serach
        search_query = request.args.get('search', '').strip()  # 1. fetch user data
    
        query = Plant.query.filter_by(already_owned=True, user_id=current_user.id)     
        # 2. base query ALWAYS "my plants"
    
        # 3. IF user, ADD fitler
        query = query.filter(
            db.or_(
                Plant.common_name.ilike(f'%{search_query}%'),
                Plant.latin_name.ilike(f'%{search_query}%')
            )
        ) if search_query else query  # if empty - leave base query
    
        my_plants = query.all()  # 4. NOW go to db
    
        return render_template('plants/my_plants.html', plants=my_plants, search_query=search_query)



class AddPlantView(MethodView):
    decorators = [login_required]

    def get(self):
        return render_template('plants/add_plant.html')

    def post(self):
        conditions = ','.join(request.form.getlist('conditions'))
        plant = Plant(
            common_name=request.form['common_name'],
            latin_name=request.form['latin_name'],
            conditions=conditions,
            already_owned=request.form.get('already_owned') == 'on'
        )
        plant.user_id = current_user.id

        file = request.files.get('image')
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            filename = f"{timestamp}_{filename}"
            file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
            plant.image_path = filename

        db.session.add(plant)
        db.session.commit()

        flash('Plant added!', 'success')
        if plant.already_owned:
            return redirect(url_for('main.my_plants'))
        else:
            return redirect(url_for('main.wishlist'))


class AddBulkView(MethodView):
    decorators = [login_required]

    def get(self):  # formularz
        return render_template('plants/bulk_add.html')

    def post(self):
        plants_data = request.get_json()

        if not plants_data or not isinstance(plants_data,list):
            return jsonify({'error': 'Expected a list of plants'}), 400
        
        added = []
        for single_plant in plants_data:
            plant = Plant(common_name=single_plant['common_name'],latin_name=single_plant['latin_name'],
                conditions=single_plant['conditions'],
                already_owned=single_plant.get('already_owned', False))
            
            plant.user_id = current_user.id
            db.session.add(plant)
            added.append(single_plant['common_name'])

        db.session.commit()

        return jsonify({'success': True, 'added': added, 'count': len(added)}), 201



class SinglePlantView(MethodView):
    decorators = [login_required]

    def get(self, plant_id):  # plant details
        plant = Plant.query.get_or_404(plant_id)

        if plant.user_id != current_user.id:
            flash('Access denied', 'error')
            return redirect(url_for('main.my_plants'))

        return render_template('plants/plant_detail.html', plant=plant)

    def delete(self, plant_id):
        plant = Plant.query.get_or_404(plant_id)

        if plant.user_id != current_user.id:
            return jsonify({'error': 'Access denied'}), 403

        db.session.delete(plant)
        db.session.commit()

        flash('Plant deleted!', 'success')
        return redirect(url_for('main.my_plants'))


class EditPlantView(MethodView):
    decorators = [login_required]

    def post(self, plant_id):
        plant = Plant.query.get_or_404(plant_id)

        if plant.user_id != current_user.id:
            flash('Access denied', 'error')
            return redirect(url_for('main.my_plants'))

        plant.common_name = request.form['common_name']
        plant.latin_name = request.form['latin_name']
        plant.conditions = ','.join(request.form.getlist('conditions'))
        plant.already_owned = request.form.get('already_owned') == 'on'

        file = request.files.get('image')
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            filename = f"{timestamp}_{filename}"
            file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
            plant.image_path = filename

        db.session.commit()

        flash('Plant updated!', 'success')
        return redirect(url_for('main.my_plants'))


    def put(self, plant_id): #edit plant (API/JSON)
        plant = Plant.query.get_or_404(plant_id)

        if plant.user_id != current_user.id:
            return jsonify({'error': 'Access denied'}), 403

        data = request.get_json()

        allowed_fields = ['already_owned', 'common_name', 'latin_name', 'conditions']

        for field in allowed_fields:
            if field in data:
                setattr(plant, field, data[field])
            
        db.session.commit()
        return jsonify({'success': True, 'message': 'Plant updated!'}), 200


class WishListView(MethodView):
    decorators = [login_required]

    def get(self):
        search_query = request.args.get('search', '').strip()

        query = Plant.query.filter_by(already_owned=False, user_id=current_user.id)

        if search_query:
            query = query.filter(db.or_(
                Plant.common_name.ilike(f'%{search_query}%'),
                Plant.latin_name.ilike(f'%{search_query}%')
            ))

        wishlist_plants = query.all()

        return render_template('plants/wishlist.html',
                               plants=wishlist_plants,
                               search_query=search_query)


class AddWishlistView(MethodView):
    decorators = [login_required]

    def get(self):
        return render_template('plants/add_wishlist.html')

    def post(self):
        conditions = ','.join(request.form.getlist('conditions'))
        plant = Plant(
            common_name=request.form['common_name'],
            latin_name=request.form['latin_name'],
            conditions=conditions,
            already_owned=False
        )
        plant.user_id = current_user.id

        file = request.files.get('image')
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            filename = f"{timestamp}_{filename}"
            file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
            plant.image_path = filename

        db.session.add(plant)
        db.session.commit()

        flash('Added to wishlist!', 'success')
        return redirect(url_for('main.wishlist'))


class WaterPlantView(MethodView):
    decorators = [login_required]

    def post(self, plant_id):
        plant = Plant.query.get_or_404(plant_id)

        if plant.user_id != current_user.id:
            return jsonify({'error': 'Access denied'}), 403

        date_str = request.form['water_date']
        water_date = datetime.strptime(date_str, '%Y-%m-%d').date()

        watering = Watering(plant_id=plant_id, date=water_date)
        db.session.add(watering)
        db.session.commit()

        flash('Watering logged!', 'success')
        return redirect(url_for('main.single_plant', plant_id=plant_id))

