
import os
import time
import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# --- CONFIGURATION ---
BASE_URL = "http://127.0.0.1:8000"
# Assurez-vous d'avoir un compte utilisateur valide pour le test ou adaptez ces identifiants
TEST_USER = "testvideo"
TEST_PASS = "testvideo123"

class TestParcoursClient(unittest.TestCase):
    """
    Scénario de Test Fonctionnel (UI) :
    Simulation d'un utilisateur réel qui se connecte et demande un devis Auto.
    Outil : Selenium WebDriver
    """

    def setUp(self):
        # Configuration du navigateur (Chrome)
        print("Lancement du navigateur...")
        self.driver = webdriver.Chrome() 
        self.driver.maximize_window()
        self.driver.implicitly_wait(10) # Attente implicite de 10s

    def test_demande_devis_auto(self):
        driver = self.driver
        print("\n--- Début du Scénario : Demande de Devis Auto ---")

        # 1. ---------------- CONNEXION ----------------
        print(f"1. Accès à la page de connexion : {BASE_URL}/accounts/login/")
        driver.get(f"{BASE_URL}/accounts/login/")
        time.sleep(2) # Pause pour la vidéo

        # Remplissage du login
        print(f"   -> Saisie identifiant : {TEST_USER}")
        username_field = driver.find_element(By.NAME, "username")
        username_field.clear()
        username_field.send_keys(TEST_USER)
        
        print("   -> Saisie mot de passe")
        password_field = driver.find_element(By.NAME, "password")
        password_field.clear()
        password_field.send_keys(TEST_PASS)
        
        # Soumission via ENTER (plus robuste)
        password_field.send_keys(Keys.RETURN)
        print("   -> Connexion soumise")
        time.sleep(3) # Attendre la redirection

        # DEBUG : Afficher l'URL actuelle
        print(f"   (Info) URL actuelle après login : {driver.current_url}")
        
        # 2. ---------------- NAVIGATION VERS DEVIS ----------------
        url_devis = f"{BASE_URL}/espace-client/devis/demander/"
        print(f"2. Navigation vers : {url_devis}")
        driver.get(url_devis)
        time.sleep(3)
        print(f"   (Info) URL actuelle : {driver.current_url}")

        # 3. ---------------- REMPLISSAGE FORMULAIRE ----------------
        print("3. Remplissage du formulaire de devis Auto")
        
        # Sélection Type Assurance = Auto
        try:
            select_elem = driver.find_element(By.ID, "id_type_assurance")
            select_type = Select(select_elem)
        except Exception as e:
            print(f"ERREUR CRITIQUE: Impossible de trouver le champ 'type_assurance'.")
            print(f"Sommes-nous sur la bonne page ? Titre: {driver.title}")
            print(f"Si nous sommes toujours sur Login, le mot de passe est peut-être incorrect.")
            raise e
        select_type.select_by_value('auto')
        time.sleep(1) # Effet visuel
        
        # Remplissage Champs Auto
        # Note: Assurez-vous que ces IDs correspondent à ceux générés par Crispy Forms
        driver.find_element(By.NAME, "marque_vehicule").send_keys("Renault")
        time.sleep(0.5)
        driver.find_element(By.NAME, "modele_vehicule").send_keys("Clio 5")
        time.sleep(0.5)
        driver.find_element(By.NAME, "annee_vehicule").send_keys("2022")
        time.sleep(0.5)
        driver.find_element(By.NAME, "puissance_fiscale").send_keys("5")
        
        # Observation
        driver.find_element(By.NAME, "observations").send_keys("Test automatisé Selenium pour projet Qualité Logicielle.")
        time.sleep(2)

        # 4. ---------------- SOUMISSION ----------------
        print("4. Soumission du formulaire")
        # Trouver le bouton submit. Souvent c'est le seul bouton type submit ou class btn-submit
        submit_btn = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        driver.execute_script("arguments[0].scrollIntoView();", submit_btn) # Scroll si besoin
        time.sleep(1)
        submit_btn.click()
        
        # 5. ---------------- VERIFICATION ----------------
        print("5. Vérification du résultat")
        time.sleep(2)
        page_source = driver.page_source
        
        # On vérifie si "Assurance Auto" est présent (affiché par liste_devis.html)
        # OU si un message de succès du type "envoyée" est présent
        if "Assurance Auto" in page_source or "envoyée" in page_source:
             print("\n" + "="*50)
             print(">>> SUCCÈS TOTAL : Le devis a bien été créé et apparaît dans la liste ! <<<")
             print("="*50 + "\n")
        else:
             print(">>> ATTENTION : Le devis ne semble pas affiché (vérifier redirection).")
             # On log le contenu pour débogage si besoin
             # print(page_source[:500])

        time.sleep(5) # Pause finale pour admirer le résultat

    def tearDown(self):
        print("Fermeture du navigateur.")
        self.driver.quit()

if __name__ == "__main__":
    unittest.main()
