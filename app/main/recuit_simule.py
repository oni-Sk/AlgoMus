import os, shutil, random
import music21
import networkx as nx
import numpy as np
from scipy.signal import find_peaks
import matplotlib.pyplot as plt

import ioMelodie
import metriques_cluster


def seuil_dist_absolu(f, y_seuil):
    """
    Retourne une liste de couples d'abscisse (x1, x2) tq
        pour tout x1 <= x <= x2 : f(x) >= y_seuil
    """
    peak_indices, _ = find_peaks(f, height=y_seuil)

    return peak_indices


def seuil_dist_relatif(f, y_rel):
    """
    Retourne une liste de couples d'abscisse (x1, x2) tq
        pour tout x1 <= x <= x2 : f(x) >= y_rel * (max f - min f)
    """
    pass


def plot_metriques_frags_graphes(output, matrice, nb_seuils, densites, hauteurs, durees, frag):
    """
    l1 / l2
    _ metriques : distribution, densité (dont pics) fonction du seuil de distance
    _ fragmentation : partition et fragments identifiés
    _ graphe : graphe aux seuils des pics donnés aux sommets identifiés par les fragments correspondants
    """
    # Donnees
    values = [matrice.item(i, j) for i in range(0, matrice.shape[0] - 1) for j in range(i + 1, matrice.shape[0])]
    seuils = np.linspace(max(values), 0, nb_seuils)

    indices_pic_densite = seuil_dist_absolu(densites, 0.9)
    seuils_pics = [seuils[i] for i in indices_pic_densite]
    densites_pics = [densites[i] for i in indices_pic_densite]

    # Metriques
    plt.xlim(0, max(values))
    fig, ax = plt.subplots(nrows=2)

    ax[0].hist(values, bins="auto")
    ax[0].set_title("Distribution des poids attribués par la mesure de distance")
    plt.ylim(0,1)
    ax[1].plot(seuils, densites)
    ax[1].set_title("Densité du graphe en fonction du seuil de distance")
    plt.plot(seuils_pics, densites_pics, "x")

    plt.subplots_adjust(hspace=0.5)
    plt.savefig(output + "metriques")
    plt.close(fig)

    # Fragmentation
    metriques_cluster.plot_fragmentation_partition(hauteurs, durees, output + "fragmentation", frag)

    # Graphe
    i = 1
    for seuil in seuils_pics:
        metriques_cluster.plot_graphe_seuil(output + "graphe_" + str(i), matrice, seuil)
        i += 1

    #Avoir le même identifiant pour les pics de densité et nom fichier graphes


def peak_frag_alea(nb_exp, taille_moy, var_alea):

    input_init = "/home/user/Documents/Stage-AlgoMus/app/data/input/"
    output_init = "/home/user/Documents/Stage-AlgoMus/app/data/output/peak_detection/"

    if os.path.isdir(output_init):
        shutil.rmtree(output_init)

    data = ["Mozart_Variante1", "Mozart_Theme"]#, "Mozart_Theme_4Variantes"]
    reps = {
        "Mozart_Theme_4Variantes": 3,
        "Mozart_Theme": 15,
        "Mozart_Variante1": 15
    }

    nb_seuils = 100

    for i_data in data:

        input_path = os.path.join(input_init, i_data)
        input_path += ".mxl"

        melodie = music21.converter.parse(input_path)
        hauteurs, durees, duree_tot = ioMelodie.sequence_notes_and_rests(melodie, 0)
        hauteurs, durees, duree_tot, fragmentation = metriques_cluster.\
            repetitions_melodie(hauteurs, durees, duree_tot, list(), reps[i_data])

        output_data_path = os.path.join(output_init, i_data)

        for i_exp in range(nb_exp):

            output_frag_path = os.path.join(output_data_path, "frag_" + str(i_exp + 1))
            if not os.path.isdir(output_frag_path):
                os.makedirs(output_frag_path)

            frag = metriques_cluster.fragmentation_aleatoire_2(taille_moy, var_alea, durees, duree_tot)
            matrice_l1 = metriques_cluster.init_L1(hauteurs, durees, frag)
            matrice_l2 = metriques_cluster.init_L2(hauteurs, durees, frag)

            output_final_path = os.path.join(output_frag_path, "l1_")
            _, _, densites, _ = metriques_cluster.metriques_seuil_progressif_dclustr(matrice_l1, nb_seuils)
            plot_metriques_frags_graphes(output_final_path, matrice_l1, nb_seuils, densites, hauteurs, durees, frag)

            #output_final_path = os.path.join(output_frag_path, "l2_")
            #_, _, densites, _ = metriques_cluster.metriques_seuil_progressif_dclustr(matrice_l2, nb_seuils)
            #plot_metriques_frags_graphes(output_final_path)


def heuristique_fragmentation_initiale(hauteurs, durees, duree_tot):
    pass


def seuil_remarquable(matrice, nb_seuils):
    """
    Distribution et densité examinées pour détecter un seuil particulier à partir duquel les clusters sont bien délimités

    Retourne (seuils, clusters) la valeur du seuil et les clusters non-isolés
    Retourne (-1, None) si aucun seuil identifié
    """
    #_, _, densites, _ = metriques_cluster.metriques_seuil_progressif_dclustr(matrice, nb_seuils)
    #seuils = np.linspace(np.amax(matrice), 0, nb_seuils)
    #indices_pic_densite = seuil_dist_absolu(densites, 0.9)
    #seuils_pics = [seuils[i] for i in indices_pic_densite]
    pass


def metriques_fragmentation(matrice):
    pass


def choix_voisin_alea(frag):
    pass


def proba_recalcul_matrice():
    """
        Proba de recalculer la matrice de distance / densité à l'étape i.
        Clusters et Métriques disponibles pour la solution i - 1 ?
            2 cas :
        _ Oui
        _ Non
    """
    pass


def proba_garder_voisin():
    """
        Proba de conserver la solution voisine choisie à l'étape i.
        Clusters et Métriques disponibles pour la solution i - 1 ?
        Clusters et Métriques disponibles pour la solution i ?
            4 cas :
        _ i - 1 : Oui // i : Oui
        _ i - 1 : Oui // i : Non
        _ i - 1 : Non // i : Oui
        _ i - 1 : Non // i : Non
    """
    pass


def recuit_simule(input_data, nb_iterations, p_metriques=1):

    # Données initiales

    temperatures = np.linspace(1, 0, nb_iterations)
    nb_seuils = 100

    melodie = music21.converter.parse(input_data)
    hauteurs, durees, duree_tot = ioMelodie.sequence_notes_and_rests(melodie, 0)


    # Solution initiale - Première itération // initialisation étape i - 1 et étape i

    frag = heuristique_fragmentation_initiale(hauteurs, durees, duree_tot)
    matrice_l1 = metriques_cluster.init_L1(hauteurs, durees, frag)

    res_seuil, res_clusters = seuil_remarquable(matrice_l1, nb_seuils)
    res_poids, res_taille = metriques_fragmentation(matrice_l1) if res_seuil != -1 else (-1, -1)


    # Boucle du recuit simulé
    # ajouter stabilité moy métriques à la condition d'arrêt / nb ité sans changer solution

    i_temp = 0
    while temperatures[i_temp] > 0:

        frag_vois = choix_voisin_alea(frag)

        # proba_recalcul_matrice fct de clusters dispos ou non étape i - 1 (res)
        if random.uniform(0, 1) <= proba_recalcul_matrice():
            matrice_vois = metriques_cluster.init_L1(hauteurs, durees, frag_vois)
            vois_seuil, vois_clusters = seuil_remarquable(matrice_vois, nb_seuils)
            vois_poids, vois_taille = metriques_fragmentation(matrice_vois) if res_seuil != -1 else (-1, -1)

        # proba_garder_voisin fct de clusters dispos ou non étape i - 1 et i (res et vois)
        if random.uniform(0, 1) <= proba_garder_voisin():
            frag, matrice_l1 = frag_vois, matrice_vois
            res_seuil, res_clusters, res_poids, res_taille = vois_seuil, vois_clusters, vois_poids, vois_taille

    i_temp += 1


if __name__ == "__main__":

    peak_frag_alea(1, 16, 0.5)

    #input_data = "/home/user/Documents/Stage-AlgoMus/app/data/input/Mozart_Theme.mxl"
    #recuit_simule(input_data)

    # input = "/home/user/Documents/Stage-AlgoMus/app/data/input/Mozart_Theme_4Variantes.mxl"
    # output = "/home/user/Documents/Stage-AlgoMus/app/data/output/peak_detection/Mozart_Theme_4Variantes/"
    # frag = [0, 16, 36, 88, 148, 194, 241, 279, 307, 364, 412]
    #
    # melodie = music21.converter.parse(input)
    # hauteurs, durees, duree_tot = ioMelodie.sequence_notes_and_rests(melodie, 0)
    #
    # nb_seuils = 100
    # matrice_l1 = metriques_cluster.init_L1(hauteurs, durees, frag)
    # _, _, densites, _ = metriques_cluster.metriques_seuil_progressif_dclustr(matrice_l1, nb_seuils)
    # plot_metriques_frags_graphes(output, matrice_l1, nb_seuils, densites, hauteurs, durees, frag)

