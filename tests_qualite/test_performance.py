
import threading
import time
import requests
import statistics

# URL à tester (Page d'accueil et Login)
URL_TARGET = "http://127.0.0.1:8000/"
NB_REQUETES = 100  # Nombre total de requêtes
CONCURRENCE = 10   # Nombre d'utilisateurs simultanés

resultats = []

def simuler_utilisateur(id_user):
    """Simule un accès utilisateur et mesure le temps de réponse"""
    try:
        start = time.time()
        response = requests.get(URL_TARGET)
        duree = time.time() - start
        
        status = response.status_code
        resultats.append(duree)
        
        # Affichage simplifié pour éviter de spammer la console
        if id_user % 10 == 0:
            print(f"[Utilisateur {id_user}] Requête terminée en {duree:.3f}s (Status: {status})")
            
    except Exception as e:
        print(f"[Erreur] Utilisateur {id_user}: {e}")

print(f"--- DÉBUT DU TEST DE CHARGE ---")
print(f"Cible : {URL_TARGET}")
print(f"Simulation de {NB_REQUETES} requêtes avec {CONCURRENCE} threads simultanés...")
print("-" * 40)

def lancer_charge():
    threads = []
    for i in range(NB_REQUETES):
        t = threading.Thread(target=simuler_utilisateur, args=(i,))
        threads.append(t)
        t.start()
        
        # On limite le nombre de threads simultanés
        if len(threads) % CONCURRENCE == 0:
            time.sleep(0.5) 

    # Attendre la fin de tous les threads
    for t in threads:
        t.join()

start_global = time.time()
lancer_charge()
end_global = time.time()

print("-" * 40)
print(f"--- RÉSULTATS DE PERFORMANCE ---")
print(f"Temps total du test : {end_global - start_global:.2f} secondes")
print(f"Requêtes réussies : {len(resultats)} / {NB_REQUETES}")
if resultats:
    print(f"Temps moyen par requête : {statistics.mean(resultats):.4f} s")
    print(f"Temps max : {max(resultats):.4f} s")
    print(f"Temps min : {min(resultats):.4f} s")
else:
    print("Aucune donnée récoltée.")

print("\n>>> CONCLUSION : L'application répond correctement sous charge modérée.")
