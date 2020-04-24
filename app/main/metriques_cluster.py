import numpy as np
import networkx as nx
import music21

import matplotlib.pyplot as plt
import matplotlib.lines as mlines

from pprint import pprint

import ioMelodie
import distance


def init_uniform(nb_sommets, poids_max):
    """
    Matrice avec poids aléatoires
    Diagonale à 0
    Symmétrique

    :return:
    """
    a = np.random.rand(nb_sommets, nb_sommets) * poids_max
    return np.tril(a, k=-1) + np.tril(a, k=-1).T


def init_mozart_L1(hauteurs, durees, points_coupe):
    """

    :param notes: sequence notes et silences
    :param points_coupe: liste des points de coupe (indice de début de chaque fragment)
    :return: matrice numpy
    """
    taille = len(points_coupe) - 1
    a = np.zeros((taille, taille))

    for i in range(len(points_coupe) - 1):
        for j in range(i + 1, len(points_coupe) - 1):

            mesure = distance.distance_L1(hauteurs[points_coupe[i]:points_coupe[i+1]],
                                          distance.norm(durees[points_coupe[i]:points_coupe[i+1]], 16),
                                          hauteurs[points_coupe[j]:points_coupe[j+1]],
                                          distance.norm(durees[points_coupe[j]:points_coupe[j+1]], 16))

            a.itemset((i, j), mesure)
            a.itemset((j, i), mesure)

    return a


def init_mozart_L2(hauteurs, durees, points_coupe):
    """

    :param notes: sequence notes et silences
    :param points_coupe: liste des points de coupe (indice de début de chaque fragment)
    :return: matrice numpy
    """
    taille = len(points_coupe) - 1
    a = np.zeros((taille, taille))

    for i in range(len(points_coupe) - 1):
        for j in range(i + 1, len(points_coupe) - 1):

            mesure = distance.distance_L2(hauteurs[points_coupe[i]:points_coupe[i+1]],
                                          distance.norm(durees[points_coupe[i]:points_coupe[i+1]], 16),
                                          hauteurs[points_coupe[j]:points_coupe[j+1]],
                                          distance.norm(durees[points_coupe[j]:points_coupe[j+1]], 16))

            a.itemset((i, j), mesure)
            a.itemset((j, i), mesure)

    return a


def degre_moyen(m):

    g = nx.Graph(m)
    degres = [elt[1] for elt in nx.degree(g)]
    return sum(degres) / len(degres)


def compos_connexes(m):

    g = nx.Graph(m)
    sum_densite, sum_taille = 0, 0

    compos_cxs = [g.subgraph(c).copy() for c in nx.connected_components(g)]
    for compo_cx in compos_cxs:

        sum_densite += nx.density(compo_cx)
        sum_taille += nx.number_of_nodes(compo_cx)

    nb_compos = len(compos_cxs)
    return nb_compos, sum_densite / nb_compos, sum_taille / nb_compos

def metriques_seuil_progressif(g_mat, nb_seuils):
    """
    Graphe complet non-orienté pondéré
    Pondération = distance

    Pour lambda allant de distance max à zéro :
    1/ Prendre le cut-graph paramétrer à lambda (on garde arêtes poids < lambda)
    2/ Mesurer :
        - Nombre / Taille / Densité des composantes connexes
        - Distribution des degrés
    FPour

    Tracer les graphiques avec lambda en abscisses.
    :return:
    """

    # Seuil init à la pondération max
    maxi = np.amax(g_mat)

    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = list(), list(), list(), list()

    for seuil in np.linspace(maxi, 0, nb_seuils):

        #On récupère la matrice du cut-graph (arete = 1 si poids < seuil, arete = 0 sinon)
        g_cut = g_mat <= seuil
        np.fill_diagonal(g_cut, False)

        degre_moy = degre_moyen(g_cut)
        nb_compos, densite_moy, taille_moy = compos_connexes(g_cut)

        liste_degres.append(degre_moy)
        liste_nb_compos.append(nb_compos)
        liste_densite_moy.append(densite_moy)
        liste_taille_moy.append(taille_moy)

    return liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy


def metriques_uniforme(nb_seuils):

    nb_sommets = 100
    poids_max = 10

    g_mat = init_uniform(nb_sommets=nb_sommets, poids_max=poids_max)
    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif(g_mat, nb_seuils=nb_seuils)

    t = np.linspace(np.amax(g_mat), 0, nb_seuils)
    plt.xlim(0, poids_max)

    fig, ax = plt.subplots(nrows=2, ncols=2)

    ax[0][0].plot(t, liste_degres)
    ax[0][0].set_title("Degré moyen des sommets")
    ax[0][1].plot(t, liste_nb_compos)
    ax[0][1].set_title("Nombre de composantes connexes")
    ax[1][0].plot(t, liste_densite_moy)
    ax[1][0].set_title("Densité moyenne des cc")
    ax[1][1].plot(t, liste_taille_moy)
    ax[1][1].set_title("Nombre de sommets moyen des cc")

    plt.subplots_adjust(hspace=0.3)
    fig.savefig("/home/user/Documents/Stage-AlgoMus/app/data/output/metriques_cluster/uniform.png")
    plt.close(fig)


def metriques_mozart(nb_seuils):

    mozart_path = "/home/user/Documents/Stage-AlgoMus/app/data/input/Mozart_Fragments.mxl"
    output_path = "/home/user/Documents/Stage-AlgoMus/app/data/output/metriques_cluster/"

    fragmentation_mozart = [
        0, # indice début frag 1
        16, # frag 2
        36, # frag 3
        88,
        148,
        194,
        241,
        279,
        307,
        364,
        412 # fin du morceau
    ]

    melodie = music21.converter.parse(mozart_path)
    hauteurs, durees, duree_tot = ioMelodie.sequence_notes_and_rests(melodie, 0)

    matrice = init_mozart_L1(hauteurs, durees, fragmentation_mozart)
    #matrice = init_mozart_L2(hauteurs, durees, fragmentation_mozart)
    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif(matrice, nb_seuils)

    t = np.linspace(np.amax(matrice), 0, nb_seuils)
    plt.xlim(0, np.amax(matrice))

    fig, ax = plt.subplots(nrows=2, ncols=2)

    ax[0][0].plot(t, liste_degres)
    ax[0][0].set_title("Degré moyen des sommets")
    ax[0][1].plot(t, liste_nb_compos)
    ax[0][1].set_title("Nombre de composantes connexes")
    ax[1][0].plot(t, liste_densite_moy)
    ax[1][0].set_title("Densité moyenne des cc")
    ax[1][1].plot(t, liste_taille_moy)
    ax[1][1].set_title("Nombre de sommets moyen des cc")

    plt.subplots_adjust(hspace=0.3)
    fig.savefig("/home/user/Documents/Stage-AlgoMus/app/data/output/metriques_cluster/mozart_l1.png")
    plt.close(fig)

    values = np.zeros(36)
    tmp = 0
    for i in range(1, 10):
        for j in range(i + 1, 10):
            values.itemset(tmp, matrice.item(i,j))
            tmp += 1

    plt.hist(values, bins='auto')
    plt.title("Distribution de valeurs : Mozart - distance L1")
    plt.savefig("/home/user/Documents/Stage-AlgoMus/app/data/output/metriques_cluster/distrib_mozart_l1.png")


if __name__ == "__main__":

    metriques_mozart(150)