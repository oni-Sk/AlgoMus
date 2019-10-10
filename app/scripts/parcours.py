import random

def marcheAleatoire(graphe, nbPas):
    """
    Sommet de départ de la marche choisi équiprobablement parmi l'ensemble des sommets du graphe.

    Le prochain sommet à parcourir est choisi équiprobablement parmi l'ensemble des successeurs du sommet en cours.

    :param graphe:
    :param coloration:
    :return:
    """
    racine = random.choice(list(graphe.suiv.keys()))
    parcours = [racine]

    tmp = racine
    for i in range(nbPas):
        new = random.choice(list(graphe.suiv[tmp]))
        parcours.append(new)
        tmp = new

    return parcours


def export(nomFichier, parcours):
    """

    :param parcours:
    :return:
    """
    parcoursFile = open(nomFichier, "wt")

    for i in range(len(parcours) - 1):
        parcoursFile.write(parcours[i] + ',')
    parcoursFile.write(parcours[-1])

    parcoursFile.close()
