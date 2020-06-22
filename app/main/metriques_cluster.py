import numpy as np
import networkx as nx
import music21
import random
import os, shutil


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


def durees_frag(frag, durees):

    durees_tot = [0] * (len(frag) - 1)

    for i_frag in range(len(frag) - 1):
        for i_duree in durees[frag[i_frag]:frag[i_frag+1]]:

            durees_tot[i_frag] += i_duree

    return durees_tot


def init_L1(hauteurs, durees, points_coupe):
    """

    :param notes: sequence notes et silences
    :param points_coupe: liste des points de coupe (indice de début de chaque fragment)
    :return: matrice numpy
    """
    taille = len(points_coupe) - 1
    durees_tot = durees_frag(points_coupe, durees)

    a = np.zeros((taille, taille))

    epsilon = 0.00001

    for i in range(len(points_coupe) - 1):
        for j in range(i + 1, len(points_coupe) - 1):

            mesure = distance.distance_L1(hauteurs[points_coupe[i]:points_coupe[i+1]],
                                          distance.norm(durees[points_coupe[i]:points_coupe[i+1]], durees_tot[i]),
                                          hauteurs[points_coupe[j]:points_coupe[j+1]],
                                          distance.norm(durees[points_coupe[j]:points_coupe[j+1]], durees_tot[j]))
            if mesure == 0:
                mesure = epsilon

            a.itemset((i, j), mesure)
            a.itemset((j, i), mesure)

    return a


def init_L2(hauteurs, durees, points_coupe):
    """

    :param notes: sequence notes et silences
    :param points_coupe: liste des points de coupe (indice de début de chaque fragment)
    :return: matrice numpy
    """
    taille = len(points_coupe) - 1
    durees_tot = durees_frag(points_coupe, durees)

    a = np.zeros((taille, taille))

    epsilon = 0.00001

    for i in range(len(points_coupe) - 1):
        for j in range(i + 1, len(points_coupe) - 1):

            mesure = distance.distance_L2(hauteurs[points_coupe[i]:points_coupe[i+1]],
                                          distance.norm(durees[points_coupe[i]:points_coupe[i+1]], durees_tot[i]),
                                          hauteurs[points_coupe[j]:points_coupe[j+1]],
                                          distance.norm(durees[points_coupe[j]:points_coupe[j+1]], durees_tot[j]))

            if mesure == 0:
                mesure = epsilon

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
    sum_aretes, sum_taille, max_aretes = 0, 0, 0
    nb_cl_non_isoles = 0

    clusters = cluster.dclustr(m)
    clusters_sg = [g.subgraph(c).copy() for c in clusters]

    for i_sg in range(len(clusters_sg)):

        sum_aretes += nx.number_of_edges(clusters_sg[i_sg])
        max_aretes += len(clusters[i_sg]) * (len(clusters[i_sg]) - 1) / 2

        if nx.number_of_nodes(clusters_sg[i_sg]) > 1:
            sum_taille += nx.number_of_nodes(clusters_sg[i_sg])
            nb_cl_non_isoles += 1

    nb_clusters = len(clusters_sg)
    if max_aretes == 0:
        densite = 1
    else:
        densite = sum_aretes / max_aretes

    if nb_cl_non_isoles == 0:
        taille_moy = 1
    else:
        taille_moy = sum_taille / nb_cl_non_isoles

    return nb_clusters, densite, taille_moy


def compos_connexes(m):

    g = nx.Graph(m)
    sum_aretes, sum_taille, max_aretes = 0, 0, 0
    nb_cp_non_isoles = 0

    compos_cxs = [g.subgraph(c).copy() for c in nx.connected_components(g)]
    for compo_cx in compos_cxs:

        sum_aretes += nx.number_of_edges(compo_cx)
        max_aretes += nx.number_of_nodes(compo_cx) * (nx.number_of_nodes(compo_cx) - 1) / 2

        if nx.number_of_nodes(compo_cx) > 1:
            sum_taille += nx.number_of_nodes(compo_cx)
            nb_cp_non_isoles += 1

    nb_compos = len(compos_cxs)
    if max_aretes == 0:
        densite = 1
    else:
        densite = sum_aretes / max_aretes

    if nb_cp_non_isoles == 0:
        taille_moy = 1
    else:
        taille_moy = sum_taille / nb_cp_non_isoles

    return nb_compos, densite, taille_moy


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


def metriques_moy_shuffle_connx(nb_exp, nb_seuils, mat):
    res_nb_cl, res_taille, res_densite = [0] * nb_seuils, [0] * nb_seuils, [0] * nb_seuils
    tmp_dg, tmp_nb_cl, tmp_taille, tmp_densite = list(), list(), list(), list()
    for i_exp in range(nb_exp):

        mat = shuffle_mat_sym(mat)
        tmp_dg, tmp_nb_cl, tmp_taille, tmp_densite = metriques_seuil_progressif_compos_connexes(mat, nb_seuils)

        for i_seuil in range(nb_seuils):
            res_nb_cl[i_seuil] += tmp_nb_cl[i_seuil]
            res_taille[i_seuil] += tmp_taille[i_seuil]
            res_densite[i_seuil] += tmp_densite[i_seuil]

    res_nb_cl = [x / nb_exp for x in res_nb_cl]
    res_taille = [x / nb_exp for x in res_taille]
    res_densite = [x / nb_exp for x in res_densite]

    return res_nb_cl, res_taille, res_densite


def metriques_moy_shuffle_dclustr(nb_exp, nb_seuils, mat):

    res_nb_cl, res_taille, res_densite = [0] * nb_seuils, [0] * nb_seuils, [0] * nb_seuils
    tmp_dg, tmp_nb_cl, tmp_taille, tmp_densite = list(), list(), list(), list()
    for i_exp in range(nb_exp):

        mat = shuffle_mat_sym(mat)
        tmp_dg, tmp_nb_cl, tmp_taille, tmp_densite = metriques_seuil_progressif_dclustr(mat, nb_seuils)

        for i_seuil in range(nb_seuils):

            res_nb_cl[i_seuil] += tmp_nb_cl[i_seuil]
            res_taille[i_seuil] += tmp_taille[i_seuil]
            res_densite[i_seuil] += tmp_densite[i_seuil]

    res_nb_cl = [x / nb_exp for x in res_nb_cl]
    res_taille = [x / nb_exp for x in res_taille]
    res_densite = [x / nb_exp for x in res_densite]

    return res_nb_cl, res_taille, res_densite


def fragmentation_aleatoire(nb_frag, taille_seq):
    """
    Fragments de taille >= 2
    """
    while True:

        frag_alea = list()
        frag_alea.append(0)

        for i in range(nb_frag - 1):
            # On ne peut pas avoir de fragment de taille 0 ou 1 d'où 2 et - 2.
            frag_alea.append(random.randint(2, taille_seq - 2))

        frag_alea.append(taille_seq)
        frag_alea.sort()

        consecutive_double = False
        for i in range(len(frag_alea) - 1):
            if frag_alea[i] + 1 == frag_alea[i + 1] or frag_alea[i] == frag_alea[i + 1]:
                consecutive_double = True
                break

        if not consecutive_double:
            break

    return frag_alea


def fragmentation_aleatoire_2(taille_moy, ecart_type, durees, duree_tot):
    """
    Fragments taille >= 2
    """
    frag_alea = list()
    frag_alea.append(0)

    i_duree = 0
    sum_duree = 0

    while sum_duree + taille_moy + ecart_type < duree_tot:

        tmp_taille = np.random.normal(taille_moy, ecart_type)
        #On randomise si fragment taill 1, ou duree fragment superieur duree totale
        while tmp_taille <= durees[i_duree] or sum_duree + tmp_taille > duree_tot - durees[-2] - durees[-1]:
            tmp_taille = np.random.normal(taille_moy, ecart_type)

        tmp_duree = 0
        while tmp_duree < tmp_taille:
            tmp_duree += durees[i_duree]
            i_duree += 1

        sum_duree += tmp_duree
        frag_alea.append(i_duree)

    frag_alea.append(len(durees))
    return frag_alea


def metriques_frag_alea_mozart(frag_alea, nb_shuf, nb_seuils, mode1, mode2,  hauteurs, durees, duree_tot):

    all_values = list()

    moy_deg, moy_nb_cl, moy_taille, moy_densite = list(), list(), list(), list()
    shuf_nb_cl, shuf_taille, shuf_densite = list(), list(), list()

    if mode1 == "l1" and mode2 == "connx":

        mat = init_L1(hauteurs, durees, frag_alea)

        for i in range(0, mat.shape[0] - 1):
            for j in range(i + 1, mat.shape[0]):
                all_values.append(mat.item(i, j))

        moy_deg, moy_nb_cl, moy_densite, moy_taille = metriques_seuil_progressif_compos_connexes(mat, nb_seuils)
        shuf_nb_cl, shuf_densite, shuf_taille = metriques_moy_shuffle_connx(nb_shuf, nb_seuils, mat)

    elif mode1 == "l1" and mode2 == "dclustr":

        mat = init_L1(hauteurs, durees, frag_alea)

        for i in range(0, mat.shape[0] - 1):
            for j in range(i + 1, mat.shape[0]):
                all_values.append(mat.item(i, j))

        moy_deg, moy_nb_cl, moy_densite, moy_taille = metriques_seuil_progressif_dclustr(mat, nb_seuils)
        shuf_nb_cl, shuf_densite, shuf_taille = metriques_moy_shuffle_dclustr(nb_shuf, nb_seuils, mat)

    elif mode1 == "l2" and mode2 == "connx":

        mat = init_L2(hauteurs, durees, frag_alea)

        for i in range(0, mat.shape[0] - 1):
            for j in range(i + 1, mat.shape[0]):
                all_values.append(mat.item(i, j))

        moy_deg, moy_nb_cl, moy_densite, moy_taille = metriques_seuil_progressif_compos_connexes(mat, nb_seuils)
        shuf_nb_cl, shuf_densite, shuf_taille = metriques_moy_shuffle_connx(nb_shuf, nb_seuils, mat)

    elif mode1 == "l2" and mode2 == "dclustr":

        mat = init_L2(hauteurs, durees, frag_alea)

        for i in range(0, mat.shape[0] - 1):
            for j in range(i + 1, mat.shape[0]):
                all_values.append(mat.item(i, j))

        moy_deg, moy_nb_cl, moy_densite, moy_taille = metriques_seuil_progressif_dclustr(mat, nb_seuils)
        shuf_nb_cl, shuf_densite, shuf_taille = metriques_moy_shuffle_dclustr(nb_shuf, nb_seuils, mat)

    return all_values, moy_deg, moy_nb_cl, moy_taille, moy_densite, shuf_nb_cl, shuf_taille, shuf_densite


def mutations_hauteurs(hauteurs, taux_mutation):

    h_min = min(hauteurs)
    h_max = max(hauteurs)

    pos = random.sample(range(len(hauteurs)), int(taux_mutation * len(hauteurs)))

    for i_pos in pos:
        hauteurs[i_pos] = random.randint(h_min, h_max)

    return hauteurs


def metriques_mozart_thq(hauteurs, durees, duree_tot, fragmentation, output_path, nb_seuils):

    nb_shuf = 25

    plot_fragmentation_partition(hauteurs, durees, output_path + "fragmentation_thq", fragmentation)

    # L1 - tests compo_connx
    matrice_l1 = init_L1(hauteurs, durees, fragmentation)
    maxi_l1 = np.amax(matrice_l1)

    nom = "mozart_l1_connx_"
    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_compos_connexes(
        matrice_l1, nb_seuils)
    plot_1(output_path + nom[0:-6] + "distrib_thq", matrice_l1, nb_seuils, liste_degres)
    plot_2(output_path + nom + "thq_init", maxi_l1, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)
    liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_moy_shuffle_connx(nb_shuf, nb_seuils, matrice_l1)
    plot_2(output_path + nom + "thq_shuffleMoy", maxi_l1, nb_seuils, liste_nb_compos, liste_taille_moy,
           liste_densite_moy)

    nom = "mozart_l1_dclustr_"
    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_dclustr(matrice_l1,
                                                                                                            nb_seuils)
    plot_2(output_path + nom + "thq_init", maxi_l1, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)
    liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_moy_shuffle_dclustr(nb_shuf, nb_seuils, matrice_l1)
    plot_2(output_path + nom + "thq_shuffleMoy", maxi_l1, nb_seuils, liste_nb_compos, liste_taille_moy,
           liste_densite_moy)

    matrice_l2 = init_L2(hauteurs, durees, fragmentation)
    maxi_l2 = np.amax(matrice_l2)

    nom = "mozart_l2_connx_"
    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_compos_connexes(
        matrice_l2, nb_seuils)
    plot_1(output_path + nom[0:-6] + "distrib_thq", matrice_l2, nb_seuils, liste_degres)
    plot_2(output_path + nom + "thq_init", maxi_l2, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)
    liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_moy_shuffle_connx(nb_shuf, nb_seuils, matrice_l2)
    plot_2(output_path + nom + "thq_shuffleMoy", maxi_l2, nb_seuils, liste_nb_compos, liste_taille_moy,
           liste_densite_moy)

    nom = "mozart_l2_dclustr_"
    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_dclustr(matrice_l2,
                                                                                                            nb_seuils)
    plot_2(output_path + nom + "thq_init", maxi_l2, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)
    liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_moy_shuffle_dclustr(nb_shuf, nb_seuils, matrice_l2)
    plot_2(output_path + nom + "thq_shuffleMoy", maxi_l2, nb_seuils, liste_nb_compos, liste_taille_moy,
           liste_densite_moy)


def metriques_mozart_alea(hauteurs, durees, duree_tot, output_path, nb_seuils, sigma_taille_frag):
    """
    Thème et variantes, 2 motifs A et B

    :param nb_seuils: Nb de points calculés sur les courbes
    :param nb_reps: Combien de fois on duplique la séquence de notes
    :param sigma_taille_frag: Ecart-type dans la gaussienne tirage aléa taille fragment (frag_alea)
    :return:
    """
    nb_shuf = 25

    for i_frag_alea in range(5):

        frag_alea = fragmentation_aleatoire_2(16, sigma_taille_frag, durees, duree_tot)
        plot_fragmentation_partition(hauteurs, durees, output_path + "fragmentation_alea_" + str(i_frag_alea), frag_alea)

        nom = "mozart_l1_connx_"
        all_values, moy_deg, moy_nb_cl, moy_taille, moy_densite, shuf_nb_cl, shuf_taille, shuf_densite =\
            metriques_frag_alea_mozart(frag_alea, nb_shuf, nb_seuils, "l1", "connx", hauteurs, durees, duree_tot)
        plot_1_alea(output_path + nom[0:-6] + "distrib_alea_" + str(i_frag_alea), all_values, nb_seuils, moy_deg)
        plot_2(output_path + nom + "alea_" + str(i_frag_alea) + "_init", max(all_values), nb_seuils, moy_nb_cl, moy_taille, moy_densite)
        plot_2(output_path + nom + "alea_" + str(i_frag_alea) + "_shuffleMoy", max(all_values), nb_seuils, shuf_nb_cl, shuf_taille, shuf_densite)

        nom = "mozart_l1_dclustr_"
        all_values, moy_deg, moy_nb_cl, moy_taille, moy_densite, shuf_nb_cl, shuf_taille, shuf_densite = \
            metriques_frag_alea_mozart(frag_alea, nb_shuf, nb_seuils, "l1", "dclustr", hauteurs, durees, duree_tot)
        plot_2(output_path + nom + "alea_" + str(i_frag_alea) + "_init", max(all_values), nb_seuils, moy_nb_cl, moy_taille, moy_densite)
        plot_2(output_path + nom + "alea_" + str(i_frag_alea) + "_shuffleMoy", max(all_values), nb_seuils, shuf_nb_cl, shuf_taille, shuf_densite)

        nom = "mozart_l2_connx_"
        all_values, moy_deg, moy_nb_cl, moy_taille, moy_densite, shuf_nb_cl, shuf_taille, shuf_densite = \
            metriques_frag_alea_mozart(frag_alea, nb_shuf, nb_seuils, "l2", "connx", hauteurs, durees, duree_tot)
        plot_1_alea(output_path + nom[0:-6] + "distrib_alea_" + str(i_frag_alea), all_values, nb_seuils, moy_deg)
        plot_2(output_path + nom + "alea_" + str(i_frag_alea) + "_init", max(all_values), nb_seuils, moy_nb_cl, moy_taille, moy_densite)
        plot_2(output_path + nom + "alea_" + str(i_frag_alea) + "_shuffleMoy", max(all_values), nb_seuils, shuf_nb_cl, shuf_taille, shuf_densite)

        nom = "mozart_l2_dclustr_"
        all_values, moy_deg, moy_nb_cl, moy_taille, moy_densite, shuf_nb_cl, shuf_taille, shuf_densite = \
            metriques_frag_alea_mozart(frag_alea, nb_shuf, nb_seuils, "l2", "dclustr", hauteurs, durees, duree_tot)
        plot_2(output_path + nom + "alea_" + str(i_frag_alea) + "_init", max(all_values), nb_seuils, moy_nb_cl, moy_taille, moy_densite)
        plot_2(output_path + nom + "alea_" + str(i_frag_alea) + "_shuffleMoy", max(all_values), nb_seuils, shuf_nb_cl, shuf_taille, shuf_densite)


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


def plot_1_alea(path, all_values, nb_seuils, degres_moy):

    maxi = max(all_values)
    t = np.linspace(maxi, 0, nb_seuils)
    plt.xlim(0, maxi)

    fig, ax = plt.subplots(nrows=2)

    ax[0].hist(all_values, bins="auto")
    ax[0].set_title("Distribution des poids attribués par la mesure de distance")
    ax[1].plot(t, degres_moy)
    ax[1].set_title("Degré moyen des sommets")

    plt.subplots_adjust(hspace=0.5)

    plt.savefig(path)
    plt.close(fig)


def plot_2(path, maxi, nb_seuils, nbs_clusters, tailles_moy, densites_moy):

    t = np.linspace(maxi, 0, nb_seuils)
    plt.xlim(0, maxi)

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


def plot_graphe_seuil(mat, seuil):

    g_cut = (mat <= seuil) * mat
    G = nx.Graph(g_cut)
    pos = nx.spring_layout(G)

    nx.draw_networkx_nodes(G, pos, node_size=700)
    nx.draw_networkx_edges(G, pos, edgelist=G.edges(), width=2)
    nx.draw_networkx_labels(G, pos, font_size=20, font_family="sans-serif")

    #labels = nx.get_edge_attributes(G, 'weight')
    #for k in labels.keys():
    #    labels[k] = str(labels[k])[:4]
    #nx.draw_networkx_edge_labels(G, pos, edge_labels=labels, font_size=8, font_family="sans-serif")

    plt.axis("off")
    plt.show()


def plot_mozart_seuil(seuil):

    mozart_path = "/home/user/Documents/Stage-AlgoMus/app/data/input/Mozart_Fragments.mxl"
    output_path = "/home/user/Documents/Stage-AlgoMus/app/data/output/metriques_cluster/"

    fragmentation_mozart = [
        0,  # indice début frag 1
        16,  # frag 2
        36,  # frag 3
        88,
        148,
        194,
        241,
        279,
        307,
        364,
        412  # fin du morceau
    ]

    melodie = music21.converter.parse(mozart_path)
    hauteurs, durees, duree_tot = ioMelodie.sequence_notes_and_rests(melodie, 0)

    # L1 - tests compo_connx
    matrice_l1 = init_L1(hauteurs, durees, fragmentation_mozart)
    plot_graphe_seuil(matrice_l1, seuil)


def plot_fragmentation_partition(hauteurs, durees, titre, frag):

    couleurs = ["blue", "black"]
    i_couleur = 0
    i_frag = 0

    melodie = music21.stream.Stream()

    melodie.insert(0, music21.metadata.Metadata())
    melodie.metadata.title = str(frag)

    for i in range(len(hauteurs)):

        if i == frag[i_frag]:
            i_couleur = (i_couleur + 1) % 2
            i_frag += 1

        if hauteurs[i] == 0:
            n = music21.note.Rest()
            n.style.color = couleurs[i_couleur]
            n.duration.quarterLength = durees[i]
            melodie.append(n)

        elif durees[i] != 0:
            n = music21.note.Note()
            n.style.color = couleurs[i_couleur]
            n.pitch.midi = hauteurs[i]
            n.duration.quarterLength = durees[i]
            melodie.append(n)

    melodie.write("musicxml", titre)


def repetitions_melodie(hauteurs, durees, duree_tot, fragmentation, nb_reps):

    hauteurs = hauteurs * nb_reps
    durees = durees * nb_reps
    duree_tot = duree_tot * nb_reps

    tmp = fragmentation[1:]
    tmp = [tmp[i % len(tmp)] + tmp[-1] * (i // len(tmp)) for i in range(nb_reps * len(tmp))]
    fragmentation = [0] + tmp

    return hauteurs, durees, duree_tot, fragmentation


def main():

    input_init = "/home/user/Documents/Stage-AlgoMus/app/data/input/"
    output_init = "/home/user/Documents/Stage-AlgoMus/app/data/output/metriques_cluster/"

    if os.path.isdir(output_init):
        shutil.rmtree(output_init)

    data = ["Mozart_Theme_4Variantes", "Mozart_Variante1", "Mozart_Theme"]
    reps = {
        "Mozart_Theme_4Variantes": 3,
        "Mozart_Theme": 15,
        "Mozart_Variante1": 15
    }
    frags = {
        "Mozart_Theme_4Variantes": [0, 16, 36, 88, 148, 194, 241, 279, 307, 364, 412],
        "Mozart_Theme": [0, 16, 36],
        "Mozart_Variante1": [0, 52, 112]
    }

    nb_seuils = 100

    for i_data in data:

        input_path = os.path.join(input_init, i_data)
        input_path += ".mxl"
        output_data_path = os.path.join(output_init, i_data)

        pourc_mutations = {
            "Mozart_Theme_4Variantes": [0, 1, 2, 3, 4, 5, 10],
            "Mozart_Theme": [0, 5, 10, 25, 45, 70, 100],
            "Mozart_Variante1": [0, 5, 10, 25, 45, 70, 100]
        }

        for i_var_mutation in pourc_mutations[i_data]:

            output_mut_path = os.path.join(output_data_path, "Pourcentage_mutation_" + str(i_var_mutation) + "/")

            melodie = music21.converter.parse(input_path)
            hauteurs, durees, duree_tot = ioMelodie.sequence_notes_and_rests(melodie, 0)

            # Répétition de la séquence et mutations aléatoires des hauteurs de note
            hauteurs, durees, duree_tot, fragmentation = repetitions_melodie(hauteurs, durees, duree_tot, frags[i_data], reps[i_data])
            hauteurs = mutations_hauteurs(hauteurs, i_var_mutation / 100)

            if not os.path.isdir(output_mut_path):
                os.makedirs(output_mut_path)

            metriques_mozart_thq(hauteurs, durees, duree_tot, fragmentation, output_mut_path, nb_seuils)

            for i_var_taille in range(1, 6):

                output_final_path = os.path.join(output_mut_path, "Sigma_taille_" + str(i_var_taille) + "/")

                if not os.path.isdir(output_final_path):
                    os.makedirs(output_final_path)

                metriques_mozart_alea(hauteurs, durees, duree_tot, output_final_path, nb_seuils, i_var_taille)


def peak_frag_alea(nb_exp):

    input_init = "/home/user/Documents/Stage-AlgoMus/app/data/input/"
    output_init = "/home/user/Documents/Stage-AlgoMus/app/data/output/metriques_cluster/"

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

        for i_exp in range(nb_exp):

            input_path = os.path.join(input_init, i_data)
            input_path += ".mxl"
            output_data_path = os.path.join(output_init, i_data)

            melodie = music21.converter.parse(input_path)
            hauteurs, durees, duree_tot = ioMelodie.sequence_notes_and_rests(melodie, 0)

            hauteurs, durees, duree_tot, fragmentation = repetitions_melodie(hauteurs, durees, duree_tot, list(), reps[i_data])
            fragmentation = fragmentation_aleatoire_2(16, 1, durees, duree_tot)

            if not os.path.isdir(output_data_path):
                os.makedirs(output_data_path)

if __name__ == "__main__":

    #main()
    #peak_frag_alea()