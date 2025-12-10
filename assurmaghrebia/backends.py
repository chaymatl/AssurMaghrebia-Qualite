# assurmaghrebia/backends.py
from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.models import User


class EmailBackend(ModelBackend):
    """
    Authentification par email au lieu du nom d'utilisateur.
    """
    def authenticate(self, request, username=None, password=None, **kwargs):
        try:
            # Chercher l'utilisateur par email (insensible à la casse)
            user = User.objects.get(email__iexact=username)
        except User.DoesNotExist:
            return None
        except User.MultipleObjectsReturned:
            # Si plusieurs utilisateurs ont le même email, prendre le premier
            user = User.objects.filter(email__iexact=username).first()
        
        # Vérifier le mot de passe
        if user and user.check_password(password):
            return user
        return None
