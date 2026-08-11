from flask import Blueprint, redirect, url_for
from flask import Blueprint
from .views import (MyPlantsView, SinglePlantView, AddPlantView, EditPlantView,
                    WishListView, AddWishlistView, AddBulkView,
                    WaterPlantView, RegisterView, LoginView, LogoutView)

main_blueprint = Blueprint('main', __name__)


@main_blueprint.route('/')
def index():
    return redirect(url_for('main.my_plants'))


# Auth
main_blueprint.add_url_rule('/register',
    view_func=RegisterView.as_view('register'))
main_blueprint.add_url_rule('/login',
    view_func=LoginView.as_view('login'))
main_blueprint.add_url_rule('/logout',
    view_func=LogoutView.as_view('logout'))

# Plants
main_blueprint.add_url_rule('/plants/my',
    view_func=MyPlantsView.as_view('my_plants'))
main_blueprint.add_url_rule('/plants/add',
    view_func=AddPlantView.as_view('add_plant'))
main_blueprint.add_url_rule('/plants/bulk-add',
    view_func=AddBulkView.as_view('bulk_add'))
main_blueprint.add_url_rule('/plants/<int:plant_id>',
    view_func=SinglePlantView.as_view('single_plant'),methods=['GET', 'DELETE'])
main_blueprint.add_url_rule('/plants/<int:plant_id>/edit',
    view_func=EditPlantView.as_view('edit_plant'), methods=['POST', 'PUT'])
main_blueprint.add_url_rule('/plants/<int:plant_id>/water',
    view_func=WaterPlantView.as_view('water_plant'), methods=['POST'])

# Wishlist
main_blueprint.add_url_rule('/wishlist',
    view_func=WishListView.as_view('wishlist'))
main_blueprint.add_url_rule('/wishlist/add',
    view_func=AddWishlistView.as_view('add_wishlist'))