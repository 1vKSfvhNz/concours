"""
Routes API de l'application
"""

from .auth import auth_router
from .concours import concours_router
from .cours import cours_router
from .examen import examen_router
from .examen_public import examen_public_router
from .payment import payment_router
from .progression import progression_router
from .question import question_router
from .users import users_router

# Liste de toutes les routes
all_routers = [
    auth_router,
    concours_router,
    cours_router,
    examen_router,
    examen_public_router,
    payment_router,
    progression_router,
    question_router,
    users_router, 
]

__all__ = [
    "all_routers",
    "auth_router",
    "concours_router",
    "cours_router",
    "examen_router",
    "examen_public_router",
    "payment_router",
    "progression_router",
    "question_router",
    "users_router",
]