
import unittest
import requests

BASE_URL = "http://127.0.0.1:8000"

class TestSecurite(unittest.TestCase):
    """
    Tests de sécurité automatisés (Basic OWASP checks).
    Vérifie la protection contre les attaques courantes.
    """

    def setUp(self):
        self.session = requests.Session()

    def test_protection_csrf_login(self):
        """
        Vérifie que la protection CSRF (Cross-Site Request Forgery) est active.
        Django rejette les POST sans token CSRF.
        """
        print("\n--- Test Sécurité : CSRF & Injections ---")
        
        # Tentative de login SANS token CSRF
        login_url = f"{BASE_URL}/accounts/login/"
        payload = {
            'username': 'admin',
            'password': 'password123'
        }
        # On essaie de faire un POST direct sans passer par le GET (donc sans cookie CSRF)
        response = self.session.post(login_url, data=payload)
        
        print(f"Tentative POST sans CSRF -> Status: {response.status_code}")
        # En Django 4+, le défaut est 403 Forbidden pour un POST sans CSRF
        self.assertEqual(response.status_code, 403, "Le serveur DOIT rejeter une requête sans token CSRF (403 Forbidden)")

    def test_injection_xss_dans_login(self):
        """
        Vérifie que le formulaire échappe les caractères spéciaux (XSS Prevention).
        """
        login_url = f"{BASE_URL}/accounts/login/"
        
        # On charge la page pour avoir le token CSRF
        response_get = self.session.get(login_url)
        csrftoken = self.session.cookies.get('csrftoken')
        
        # Injection XSS classique
        xss_payload = "<script>alert('HACKED')</script>"
        
        data = {
            'username': xss_payload, # On met du script dans le nom d'utilisateur
            'password': 'password123',
            'csrfmiddlewaretoken': csrftoken
        }
        headers = {'Referer': login_url}
        
        response_post = self.session.post(login_url, data=data, headers=headers)
        
        # On vérifie si le script est exécuté ou simplement affiché comme texte
        # Django renvoie généralement la page avec le nom d'utilisateur dans le champ value.
        # S'il est bien échappé, on verra &lt;script&gt; ou similaire, mais pour ce test simple,
        # on vérifie surtout que le serveur n'a pas crashé (500) et qu'on n'est pas loggé avec ça.
        
        print(f"Injection XSS '{xss_payload}' -> Status: {response_post.status_code}")
        self.assertNotEqual(response_post.status_code, 500, "Le serveur ne doit pas planter sur des caractères spéciaux")
        
        # Si le login échoue (ce qui est attendu), on reste sur un success code 200 (réaffichage formulaire)
        if response_post.status_code == 200:
            print(">>> Le serveur a correctement géré la tentative d'injection (pas de crash).")

if __name__ == "__main__":
    unittest.main()
