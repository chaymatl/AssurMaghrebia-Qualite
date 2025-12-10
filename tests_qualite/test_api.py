
import unittest
import requests

BASE_URL = "http://127.0.0.1:8000"

class TestIntegrationAPI(unittest.TestCase):
    """
    Simule des tests d'API/Intégration (Équivalent Postman automates).
    Vérifie que les endpoints répondent correctement (Status 200).
    """

    def test_acces_public(self):
        """Vérifie que les pages publiques répondent 200 OK"""
        endpoints = [
            '/',
            '/accounts/login/',
            '/a-propos/',
        ]
        
        print("\n--- Test Endpoints Publics ---")
        for endpoint in endpoints:
            url = f"{BASE_URL}{endpoint}"
            response = requests.get(url)
            print(f"GET {url} -> {response.status_code}")
            self.assertEqual(response.status_code, 200, f"L'URL {url} devrait répondre 200")

    def test_page_inexistante(self):
        """Vérifie que le serveur gère bien les 404"""
        url = f"{BASE_URL}/cette-page-n-existe-pas-123456"
        response = requests.get(url)
        print(f"\nGET {url} -> {response.status_code} (Attendu: 404)")
        self.assertEqual(response.status_code, 404)

    def test_protection_redir(self):
        """Vérifie qu'on est redirigé si on essaie d'accéder au dashboard sans être connecté"""
        url = f"{BASE_URL}/espace-client/dashboard/"
        response = requests.get(url, allow_redirects=False) # On interdit la redirection auto pour voir le 302
        print(f"\nGET {url} (Non connecté) -> {response.status_code} (Attendu: 302 Redirection)")
        self.assertEqual(response.status_code, 302)

if __name__ == "__main__":
    unittest.main()
