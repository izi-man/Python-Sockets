
import socket

HOST = "127.0.0.1"
PORT = 6000

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:
    # Connexion au serveur
    client.connect((HOST, PORT))

    flux = client.makefile("r", encoding="utf-8")

    while True:
        ligne = flux.readline()

        if not ligne:
            break

        texte = ligne.rstrip("\r\n")

        # Afficher les réponses normales
        if not texte.endswith(">"):
            print(texte)
            continue

        # Afficher l'invite et attendre la réponse
        print(texte, end="", flush=True)

        try:
            reponse = input()
        except EOFError:
            break

        client.sendall(
            (reponse + "\n").encode("utf-8")
        )

except ConnectionRefusedError:
    print("Connexion refusée : serveur non démarré.")

except KeyboardInterrupt:
    print("\nDéconnexion demandée.")

except OSError as erreur:
    print(f"Erreur réseau : {erreur}")

finally:
    client.close()
    print("Connexion fermée.")
