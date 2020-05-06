import numpy as np
import networkx as nx
import music21

import matplotlib.pyplot as plt
import matplotlib.lines as mlines

from pprint import pprint

import ioMelodie
import distance
import cluster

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


def shuffle_mat_sym(mat):

    a = np.zeros(mat.shape)
    values, counts = np.unique(mat, return_counts=True)
    counts[0] -= mat.shape[0] # Non-diagonal values

    total = (mat.shape[0] * (mat.shape[0] - 1)) / 2
    positions = [(i, j) for i in range(0, mat.shape[0] - 1) for j in range(i + 1, mat.shape[0])]
    positions = np.random.permutation(positions)

    step = 0
    i_value = 0
    while i_value < values.size:

        i_count = 0
        while i_count < counts[i_value] / 2:

            pos = positions[step]
            a.itemset((pos[0], pos[1]), values[i_value])

            step += 1
            i_count += 1

        i_value += 1

    return a + a.T

def degre_moyen(m):

    g = nx.Graph(m)
    degres = [elt[1] for elt in nx.degree(g)]
    return sum(degres) / len(degres)


def infos_dclustr(m):

    g = nx.Graph(m)
    sum_densite, sum_taille = 0, 0

    clusters = cluster.dclustr(m)
    clusters_sg = [g.subgraph(c).copy() for c in clusters]

    for cluster_sg in clusters_sg:

        sum_densite += nx.density(cluster_sg)
        sum_taille += nx.number_of_nodes(cluster_sg)

    nb_clusters = len(clusters_sg)
    return nb_clusters, sum_densite / nb_clusters, sum_taille / nb_clusters


def compos_connexes(m):

    g = nx.Graph(m)
    sum_densite, sum_taille = 0, 0

    compos_cxs = [g.subgraph(c).copy() for c in nx.connected_components(g)]
    for compo_cx in compos_cxs:

        sum_densite += nx.density(compo_cx)
        sum_taille += nx.number_of_nodes(compo_cx)

    nb_compos = len(compos_cxs)
    return nb_compos, sum_densite / nb_compos, sum_taille / nb_compos


def metriques_seuil_progressif_compos_connexes(g_mat, nb_seuils):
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


def metriques_seuil_progressif_dclustr(g_mat, nb_seuils):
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

    liste_degres, liste_nb_clusters, liste_densite_moy, liste_taille_moy = list(), list(), list(), list()

    for seuil in np.linspace(maxi, 0, nb_seuils):

        #On récupère la matrice du cut-graph (arete = 1 si poids < seuil, arete = 0 sinon)
        g_cut = (g_mat <= seuil) * g_mat

        degre_moy = degre_moyen(g_cut)
        nb_clusters, densite_moy, taille_moy = infos_dclustr(g_cut)

        liste_degres.append(degre_moy)
        liste_nb_clusters.append(nb_clusters)
        liste_densite_moy.append(densite_moy)
        liste_taille_moy.append(taille_moy)

    return liste_degres, liste_nb_clusters, liste_densite_moy, liste_taille_moy


def metriques_uniforme(nb_seuils):

    nb_sommets = 100
    poids_max = 10

    g_mat = init_uniform(nb_sommets=nb_sommets, poids_max=poids_max)
    #liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_compos_connexes(g_mat, nb_seuils=nb_seuils)
    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_dclustr(g_mat, nb_seuils=nb_seuils)

    t = np.linspace(np.amax(g_mat), 0, nb_seuils)
    plt.xlim(0, poids_max)

    fig, ax = plt.subplots(nrows=2, ncols=2)

    ax[0][0].plot(t, liste_degres)
    ax[0][0].set_title("Degré moyen des sommets")
    ax[0][1].plot(t, liste_nb_compos)
    ax[0][1].set_title("Nombre de clusters")
    ax[1][0].plot(t, liste_densite_moy)
    ax[1][0].set_title("Densité moyenne des cl")
    ax[1][1].plot(t, liste_taille_moy)
    ax[1][1].set_title("Nombre de sommets moyen des cl")

    plt.subplots_adjust(hspace=0.3)
    fig.savefig("/home/user/Documents/Stage-AlgoMus/app/data/output/metriques_cluster/uniform-dclustr.png")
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

    # L1 - tests compo_connx
    matrice_l1 = init_mozart_L1(hauteurs, durees, fragmentation_mozart)
    shuffle1 = shuffle_mat_sym(matrice_l1)
    shuffle2 = shuffle_mat_sym(shuffle1)

    nom = "mozart_l1_connx_"
    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_compos_connexes(matrice_l1, nb_seuils)
    plot_1(output_path + nom + "distrib", matrice_l1, nb_seuils, liste_degres)
    plot_2(output_path + nom + "init", matrice_l1, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)

    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_compos_connexes(shuffle1, nb_seuils)
    plot_2(output_path + nom + "shuffle1", shuffle1, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)

    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_compos_connexes(shuffle2, nb_seuils)
    plot_2(output_path + nom + "shuffle2", shuffle2, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)

    # L1 - tests dclustr
    nom = "mozart_l1_dclustr_"
    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_dclustr(matrice_l1, nb_seuils)
    plot_1(output_path + nom + "distrib", matrice_l1, nb_seuils, liste_degres)
    plot_2(output_path + nom + "init", matrice_l1, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)

    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_dclustr(shuffle1, nb_seuils)
    plot_2(output_path + nom + "shuffle1", shuffle1, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)

    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_dclustr(shuffle2, nb_seuils)
    plot_2(output_path + nom + "shuffle2", shuffle2, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)

    # L2 - tests compo_connx
    matrice_l2 = init_mozart_L2(hauteurs, durees, fragmentation_mozart)
    shuffle1 = shuffle_mat_sym(matrice_l2)
    shuffle2 = shuffle_mat_sym(shuffle1)

    nom = "mozart_l2_connx_"
    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_compos_connexes(matrice_l2, nb_seuils)
    plot_1(output_path + nom + "distrib", matrice_l2, nb_seuils, liste_degres)
    plot_2(output_path + nom + "init", matrice_l2, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)

    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_compos_connexes(shuffle1, nb_seuils)
    plot_2(output_path + nom + "shuffle1", shuffle1, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)

    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_compos_connexes(shuffle2, nb_seuils)
    plot_2(output_path + nom + "shuffle2", shuffle2, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)

    # L1 - tests dclustr
    nom = "mozart_l2_dclustr_"
    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_dclustr(matrice_l2, nb_seuils)
    plot_1(output_path + nom + "distrib", matrice_l2, nb_seuils, liste_degres)
    plot_2(output_path + nom + "init", matrice_l2, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)

    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_dclustr(shuffle1, nb_seuils)
    plot_2(output_path + nom + "shuffle1", shuffle1, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)

    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_dclustr(shuffle2, nb_seuils)
    plot_2(output_path + nom + "shuffle2", shuffle2, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)


def plot_1(path, matrice, nb_seuils, degres_moy):

    values = [matrice.item(i,j) for i in range(0, matrice.shape[0] - 1) for j in range(i + 1, matrice.shape[0])]

    t = np.linspace(np.amax(matrice), 0, nb_seuils)
    plt.xlim(0, np.amax(matrice))

    fig, ax = plt.subplots(nrows=2)

    ax[0].hist(values, bins="auto")
    ax[0].set_title("Distribution des poids attribués par la mesure de distance")
    ax[1].plot(t, degres_moy)
    ax[1].set_title("Degré moyen des sommets")

    plt.subplots_adjust(hspace=0.5)

    plt.savefig(path)
    plt.close(fig)


def plot_2(path, matrice, nb_seuils, nbs_clusters, tailles_moy, densites_moy):

    t = np.linspace(np.amax(matrice), 0, nb_seuils)
    plt.xlim(0, np.amax(matrice))

    fig, ax = plt.subplots(nrows=3, figsize=(8,8))

    ax[0].plot(t, nbs_clusters)
    ax[0].set_title("Nombre de clusters")
    ax[1].plot(t, tailles_moy)
    ax[1].set_title("Nombre de sommets moyen des clusters")
    ax[2].plot(t, densites_moy)
    ax[2].set_title("Densité moyenne des clusters")

    plt.subplots_adjust(hspace=0.5)

    plt.savefig(path)
    plt.close(fig)


if __name__ == "__main__":

     metriques_mozart(75)
     #metriques_uniforme(100)
