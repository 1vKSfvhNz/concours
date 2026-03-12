# services/__init__.py

from .auth_service import AuthService
from .payment_service import PaymentService
from .concours_service import ConcoursService
from .cours_service import CoursService
from .email_service import EmailService
from .examen_public_service import ExamenPublicService
from .examen_service import ExamenService
from .progression_service import ProgressionService
from .question_service import QuestionService


# ✅ Instances des services
auth_service = AuthService()
examen_public_service = ExamenPublicService()
email_service = EmailService()
payment_service = PaymentService()
concours_service = ConcoursService()
cours_service = CoursService()
examen_service = ExamenService()
progression_service = ProgressionService()
question_service = QuestionService()


__all__ = [
    "auth_service",
    "examen_public_service",
    "email_service",
    "payment_service",
    "concours_service",
    "cours_service",
    "examen_service",
    "progression_service",
    "question_service",
]
