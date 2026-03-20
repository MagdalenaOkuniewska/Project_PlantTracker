from flask import Blueprint
from .views import PlantsView, SinglePlantView

'/plants'              # wszystkie rośliny + dodaj
'/plants/my'
'/plants/wishlist'           # moje rośliny
'/plants/bulk-add'     # dodaj wiele
'/plants/<int:id>'     # szczegóły