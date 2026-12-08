
import socket
import threading
from datetime import datetime

HOST = "127.0.0.1"
PORT = 6000

# Conversation commune
conversation = []
verrou = threading.Lock()

# Création du serveur
serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
serveur.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
serveur.bind((HOST, PORT))
serveur.listen()

# Permet de vérifier régulièrement si le serveur doit s'arrêter
serveur.settimeout(1)

print(f"Serveur en écoute sur {HOST}:{PORT}")


def envoyer(client, texte):
    """Envoyer une ligne terminée par \n."""
    client.sendall((texte + "\n").encode("utf-8"))


def ajouter_conversation(message):
    """Ajouter un message à l'historique."""
    with verrou:
        conversation.append(message)

    print(message)


def gerer_client(client, adresse):
    nom = None
    flux = client.makefile("r", encoding="utf-8")

    try:
        # 1. Demander un pseudo
        while True:
            envoyer(client, "Choisissez un pseudo >")

            pseudo = flux.readline()

            if not pseudo:
                return

            pseudo = pseudo.strip()

            if pseudo:
                nom = pseudo
                break

            envoyer(client, "Pseudo invalide.")

        # 2. Accueil
        envoyer(client, f"Bienvenue {nom} !")

        ajouter_conversation(
            f"*** {nom} s'est connecté(e)"
        )

        # 3. Menu
        while True:
            envoyer(
                client,
                "1 : écrire un message 2 : voir la conversation >"
            )

            choix = flux.readline()

            if not choix:
                break

            choix = choix.strip()

            # Choix 1 : écrire
            if choix == "1":

                envoyer(client, "Votre message >")

                message = flux.readline()

                if not message:
                    break

                # Retirer le retour à la ligne,
                # les espaces et les > à la fin
                message = message.rstrip("\r\n").rstrip("> ")

                if not message.strip():
                    envoyer(client, "Message vide.")
                    continue

                heure = datetime.now().strftime("%H:%M")

                ligne = f"[{heure}] {nom} : {message}"

                ajouter_conversation(ligne)

                envoyer(client, "Message envoyé.")

            # Choix 2 : historique
            elif choix == "2":

                envoyer(client, "--- conversation ---")

                with verrou:
                    historique = conversation.copy()

                if historique:
                    for ligne in historique:
                        envoyer(client, ligne)
                else:
                    envoyer(client, "(vide)")

                envoyer(client, "--- fin ---")

            # Choix invalide
            else:
                envoyer(client, "Choix invalide.")

    except (OSError, UnicodeError):
        pass

    finally:
        if nom is not None:
            ajouter_conversation(
                f"*** {nom} s'est déconnecté(e)"
            )

        flux.close()
        client.close()


# 4. Accepter plusieurs clients
try:
    while True:
        try:
            client, adresse = serveur.accept()

        except socket.timeout:
            continue

        thread = threading.Thread(
            target=gerer_client,
            args=(client, adresse),
            daemon=True
        )

        thread.start()

except KeyboardInterrupt:
    print("\nArrêt du serveur demandé.")

finally:
    serveur.close()
    print("Serveur arrêté.")
