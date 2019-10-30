import random
import json
import music21
from pprint import pprint

import digraph
import ioMelodie
import resolution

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


def avancement_motifs(motifs, avancements, note_en_cours):
    """

    :param motifs:
    :param note_en_cours:
    :return:
    """
    for i in range(len(motifs)):

        if motifs[i][avancements[i]] == note_en_cours:
            avancements[i] += 1
            if avancements[i] == len(motifs[i]):
                avancements[i] = 0
                print(i , "c'est-cool")
        elif motifs[i][avancements[i]] == "x" and note_en_cours[-4:] == "0.25":
            avancements[i] += 1
        else:
            avancements[i] = 0


def tirage_successeur_probas(motifs, poids, avancements, successeurs, etiquetage):
    """
    1) Chaque successeur part avec un point
    2) Chaque motif peut enchéri autant de points que son avancement
        répartis sur les sommets qui lui permettent d'être prolongé
    3) On divise les points par le nombre total de points attribués
    4) On tire aléatoirement le sommet successeur suivant les probabilités affectées
    :param motifs:
    :param avancements:
    :param successeurs:
    :return:
    """
    # 1
    points = dict()
    for suiv in successeurs:
        points[suiv] = 1
    total_point = len(successeurs)

    # 2
    for i_motif in range(len(motifs)):

        total_point += poids[i_motif] * avancements[i_motif]

        suivs_motif = list()
        for suiv in successeurs:
            if motifs[i_motif][avancements[i_motif]] == "x" and etiquetage[suiv][-4:] == "0.25"\
                    or etiquetage[suiv] == motifs[i_motif][avancements[i_motif]]:
                suivs_motif.append(suiv)

        for suiv in suivs_motif:
            points[suiv] += poids[i_motif] / len(suivs_motif)

        del suivs_motif

    # 3 - 4
    probas = list()
    for suiv in successeurs:
        probas.append(points[suiv] / total_point)

    successeur = random.choices(successeurs, weights=probas)[0]
    return successeur


def tirage_successeur_max(motifs, poids, avancements, successeurs, etiquetage):
    """
    1) Chaque successeur part avec un point
    2) Chaque motif peut enchéri autant de points que son avancement
        répartis sur les sommets qui lui permettent d'être prolongé
    3) On divise les points par le nombre total de points attribués
    4) On tire aléatoirement le sommet successeur suivant les probabilités affectées
    :param motifs:
    :param avancements:
    :param successeurs:
    :return:
    """
    # 1
    points = dict()
    for suiv in successeurs:
        points[suiv] = 1
    total_point = len(successeurs)

    # 2
    for i_motif in range(len(motifs)):

        total_point += poids[i_motif] * avancements[i_motif]

        suivs_motif = list()
        for suiv in successeurs:
            if motifs[i_motif][avancements[i_motif]] == "x" and etiquetage[suiv][-4:] == "0.25"\
                    or etiquetage[suiv] == motifs[i_motif][avancements[i_motif]]:
                suivs_motif.append(suiv)

        for suiv in suivs_motif:
            points[suiv] += poids[i_motif] / len(suivs_motif)

        del suivs_motif

    # 3 - 4

    successeur = resolution.max_value(points)
    return successeur


def suivi_motifs(motifs, avancements, etiquetage, graphe, nbPas):
    """

    :param motifs:
    :param etiquetage:
    :param graphe:
    :param nbPas:
    :return:
    """
    racine = random.choice(list(graphe.suiv.keys()))
    parcours = [racine]

    sommet_en_cours = racine
    note_en_cours = etiquetage[racine]


    for i in range(nbPas):

        note_en_cours = etiquetage[sommet_en_cours]
        avancement_motifs(motifs, avancements, note_en_cours)
        sommet_new = tirage_successeur_probas(motifs, poids, avancements, graphe.suiv[sommet_en_cours], etiquetage)
        parcours.append(sommet_new)
        sommet_en_cours = sommet_new

    return parcours


def export(nom_fichier, parcours):
    """

    :param parcours:
    :return:
    """
    parcoursFile = open(nom_fichier, "wt")

    for i in range(len(parcours) - 1):
        parcoursFile.write(parcours[i] + ',')
    parcoursFile.write(parcours[-1])

    parcoursFile.close()


if __name__ == '__main__':

    # 4 motifs à reconnaître
    motif1variante1 = ["B4_0.25", "A4_0.25", "B4_0.25"]
    motif1variante2 = ["B4_0.25", "B4_0.25", "B4_0.25"]
    motif1variante3 = ["B4_0.25", "D5_0.25", "B4_0.25"]
    motif1 = ["D5_0.25", "D5_0.5", "D5_0.25", "x", "x", "x", "D5_0.25", "D5_0.5", "D5_0.25"]

    avancements = [0] * 4
    poids = [1, 1, 1, 16]
    motifs = list()
    #motifs.append(motif0)
    motifs.append(motif1)
    motifs.append(motif1variante1)
    motifs.append(motif1variante2)
    motifs.append(motif1variante3)


    # Récupération de l'hypercube5 avec étiquetage
    # Invention3 voix1, solution qui maximise transition
    hypercube5 = digraph.Digraph()
    hypercube5.importer("/home/sonny/Documents/Stage-AlgoMus/app/data/input/graphes/Hypercube5")

    etiquetage_fichier = open("/home/sonny/Documents/Stage-AlgoMus/app/data/output/Hypercube5/J.S._Bach_Invention_No_3_in_D_Major/voix1/etiquetage28")
    etiquetage_hyp5 = json.load(etiquetage_fichier)
    etiquetage_fichier.close()

    parcours = suivi_motifs(motifs, avancements, etiquetage_hyp5, hypercube5, 2 * hypercube5.nbArcs)

    # Métadonnées plus écriture partition
    invention3 = music21.converter.parse("/home/sonny/Documents/Stage-AlgoMus/app/data/input/inventions/J.S._Bach_Invention_No_3_in_D_Major.mxl")
    metadonnees = ioMelodie.get_metadonnees(invention3, voix=0)
    metadonnees["nom"] += " - Hypercube5"

    ioMelodie.generationMelodie(
        metadonnees,
        "max transition, test suivi_motifs",
        "/home/sonny/Documents/Stage-AlgoMus/app/data/output/test_motifs.musicxml",
        parcours,
        etiquetage_hyp5
    )
