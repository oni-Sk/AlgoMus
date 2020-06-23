import os, shutil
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


def peak_frag_alea(nb_exp):

    input_init = "/home/user/Documents/Stage-AlgoMus/app/data/input/"
    output_init = "/home/user/Documents/Stage-AlgoMus/app/data/output/peak_detection/"

    if os.path.isdir(output_init):
        shutil.rmtree(output_init)

    data = ["Mozart_Theme_4Variantes", "Mozart_Variante1", "Mozart_Theme"]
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

            frag = metriques_cluster.fragmentation_aleatoire_2(16, 1, durees, duree_tot)
            matrice_l1 = metriques_cluster.init_L1(hauteurs, durees, frag)
            matrice_l2 = metriques_cluster.init_L2(hauteurs, durees, frag)

            output_final_path = os.path.join(output_frag_path, "l1_")
            _, _, densites, _ = metriques_cluster.metriques_seuil_progressif_dclustr(matrice_l1, nb_seuils)
            plot_metriques_frags_graphes(output_final_path, matrice_l1, nb_seuils, densites, hauteurs, durees, frag)

            #output_final_path = os.path.join(output_frag_path, "l2_")
            #_, _, densites, _ = metriques_cluster.metriques_seuil_progressif_dclustr(matrice_l2, nb_seuils)
            #plot_metriques_frags_graphes(output_final_path)


if __name__ == "__main__":

    peak_frag_alea(1)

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

