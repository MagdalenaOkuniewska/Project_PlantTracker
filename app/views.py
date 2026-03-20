from flask import render_template, redirect, url_for, Blueprint, request, session, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from flask.views import MethodView
from .models import Plant, PlantSchema, User
from . import db

plant_schema = PlantSchema()
plants_schema = PlantSchema(many=True)

class RegisterView(MethodView):
    def get(self):
        return render_template('auth/register.html')

    def post(self):
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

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


class PlantsView(MethodView):
    def get(self): #see all
        plants = Plant.query.all()
        
        return render_template('plants/plants_list.html', plants=plants)
    
    def post(self): #add one
        try:
            data = {
                'common_name': request.form['common_name'],
                'latin_name': request.form['latin_name'],
                'conditions': request.form['conditions'],
                'already_owned': request.form.get('already_owned') == 'on'  # checkbox
            }

            plant = Plant.create_from_json(data)

            db.session.add(plant)
            db.session.commit()

            flash('Plant added!', 'success')
            return redirect(url_for('main.plants'))
        
        except Exception as e:
            flash(f'Error {str(e)}', 'error')
            return redirect(url_for('main.plants'))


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

class AddBulkView(MethodView):
    def post(self): #zapisz wiele
        pass

    def get(self): #formularz
        pass


class SinglePlantView(MethodView):
    decorators = [login_required]

    def get(self, plant_id): #plant details
            plant = Plant.query.get_or_404(plant_id)

            if plant.user_id != current_user.id:
                flash('Access denied', 'error')
                return redirect(url_for('main.my_plants'))
            
            return render_template('plants/plant_detail.html', plant=plant)


    def put(self, plant_id):    # edycja (zmiana conditions, zaznaczenie "kupiona")
        #"kupiona": PUT: zmień already_owned z False → True
        #Automatycznie przenieś z wishlisty do "my plants"
        plant = Plant.query.get_or_404(plant_id)

        if plant.user_id != current_user.id:
            return jsonify({'error': 'Access denied'}), 403

        data = request.get_json()

        

    def delete(self, plant_id):
        pass

class WishListView(MethodView):
        def get(self):
         pass
        #Wishlist = rośliny gdzie already_owned = False
        #My Plants = rośliny gdzie already_owned = True
