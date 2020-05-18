import numpy as np
import networkx as nx
import music21
import random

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

    clusters = cluster.dclustr(m)
    clusters_sg = [g.subgraph(c).copy() for c in clusters]

    for i_sg in range(len(clusters_sg)):

        sum_aretes += nx.number_of_edges(clusters_sg[i_sg])
        max_aretes += len(clusters[i_sg]) * (len(clusters[i_sg]) - 1) / 2
        sum_taille += nx.number_of_nodes(clusters_sg[i_sg])

    nb_clusters = len(clusters_sg)
    if max_aretes == 0:
        densite = 1
    else:
        densite = sum_aretes / max_aretes

    return nb_clusters, densite, sum_taille / nb_clusters


def compos_connexes(m):

    g = nx.Graph(m)
    sum_aretes, sum_taille, max_aretes = 0, 0, 0

    compos_cxs = [g.subgraph(c).copy() for c in nx.connected_components(g)]
    for compo_cx in compos_cxs:
        sum_aretes += nx.number_of_edges(compo_cx)
        max_aretes += nx.number_of_nodes(compo_cx) * (nx.number_of_nodes(compo_cx) - 1) / 2
        sum_taille += nx.number_of_nodes(compo_cx)

    nb_compos = len(compos_cxs)
    if max_aretes == 0:
        densite = 1
    else:
        densite = sum_aretes / max_aretes

    return nb_compos, densite, sum_taille / nb_compos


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


def metriques_frag_alea_mozart(nb_exp, nb_shuf, nb_seuils, nb_frag, mode1, mode2,  hauteurs, durees):

    all_values = list()

    moy_deg, moy_nb_cl, moy_taille, moy_densite = [0] * nb_seuils, [0] * nb_seuils, [0] * nb_seuils, [0] * nb_seuils
    shuf_nb_cl, shuf_taille, shuf_densite = [0] * nb_seuils, [0] * nb_seuils, [0] * nb_seuils
    tmp_dg, tmp_nb_cl, tmp_taille, tmp_densite = list(), list(), list(), list()
    tmp2_nb_cl, tmp2_taille, tmp2_densite = list(), list(), list()

    if mode1 == "l1" and mode2 == "connx":

        for i_exp in range(nb_exp):

            frag_alea = fragmentation_aleatoire(nb_frag, len(hauteurs))
            mat = init_L1(hauteurs, durees, frag_alea)

            for i in range(0, mat.shape[0] - 1):
                for j in range(i + 1, mat.shape[0]):
                    all_values.append(mat.item(i, j))

            tmp_dg,tmp_nb_cl, tmp_densite, tmp_taille = metriques_seuil_progressif_compos_connexes(mat, nb_seuils)
            tmp2_nb_cl, tmp2_densite, tmp2_taille = metriques_moy_shuffle_connx(nb_shuf, nb_seuils, mat)

            for i_seuil in range(nb_seuils):

                moy_deg[i_seuil] += tmp_dg[i_seuil]
                moy_nb_cl[i_seuil] += tmp_nb_cl[i_seuil]
                moy_taille[i_seuil] += tmp_taille[i_seuil]
                moy_densite[i_seuil] += tmp_densite[i_seuil]

                shuf_nb_cl[i_seuil] += tmp2_nb_cl[i_seuil]
                shuf_taille[i_seuil] += tmp2_taille[i_seuil]
                shuf_densite[i_seuil] += tmp2_densite[i_seuil]

    elif mode1 == "l1" and mode2 == "dclustr":

        for i_exp in range(nb_exp):

            frag_alea = fragmentation_aleatoire(nb_frag, len(hauteurs))
            mat = init_L1(hauteurs, durees, frag_alea)

            for i in range(0, mat.shape[0] - 1):
                for j in range(i + 1, mat.shape[0]):
                    all_values.append(mat.item(i, j))

            tmp_dg, tmp_nb_cl, tmp_densite, tmp_taille = metriques_seuil_progressif_dclustr(mat, nb_seuils)
            tmp2_nb_cl, tmp2_densite, tmp2_taille = metriques_moy_shuffle_dclustr(nb_shuf, nb_seuils, mat)

            for i_seuil in range(nb_seuils):
                moy_deg[i_seuil] += tmp_dg[i_seuil]
                moy_nb_cl[i_seuil] += tmp_nb_cl[i_seuil]
                moy_taille[i_seuil] += tmp_taille[i_seuil]
                moy_densite[i_seuil] += tmp_densite[i_seuil]

                shuf_nb_cl[i_seuil] += tmp2_nb_cl[i_seuil]
                shuf_taille[i_seuil] += tmp2_taille[i_seuil]
                shuf_densite[i_seuil] += tmp2_densite[i_seuil]

    elif mode1 == "l2" and mode2 == "connx":

        for i_exp in range(nb_exp):

            frag_alea = fragmentation_aleatoire(nb_frag, len(hauteurs))
            mat = init_L2(hauteurs, durees, frag_alea)

            for i in range(0, mat.shape[0] - 1):
                for j in range(i + 1, mat.shape[0]):
                    all_values.append(mat.item(i, j))

            tmp_dg, tmp_nb_cl, tmp_densite, tmp_taille = metriques_seuil_progressif_compos_connexes(mat, nb_seuils)
            tmp2_nb_cl, tmp2_densite, tmp2_taille = metriques_moy_shuffle_connx(nb_shuf, nb_seuils, mat)

            for i_seuil in range(nb_seuils):
                moy_deg[i_seuil] += tmp_dg[i_seuil]
                moy_nb_cl[i_seuil] += tmp_nb_cl[i_seuil]
                moy_taille[i_seuil] += tmp_taille[i_seuil]
                moy_densite[i_seuil] += tmp_densite[i_seuil]

                shuf_nb_cl[i_seuil] += tmp2_nb_cl[i_seuil]
                shuf_taille[i_seuil] += tmp2_taille[i_seuil]
                shuf_densite[i_seuil] += tmp2_densite[i_seuil]

    elif mode1 == "l2" and mode2 == "dclustr":

        for i_exp in range(nb_exp):

            frag_alea = fragmentation_aleatoire(nb_frag, len(hauteurs))
            mat = init_L2(hauteurs, durees, frag_alea)

            for i in range(0, mat.shape[0] - 1):
                for j in range(i + 1, mat.shape[0]):
                    all_values.append(mat.item(i, j))

            tmp_dg, tmp_nb_cl, tmp_densite, tmp_taille = metriques_seuil_progressif_dclustr(mat, nb_seuils)
            tmp2_nb_cl, tmp2_densite, tmp2_taille = metriques_moy_shuffle_dclustr(nb_shuf, nb_seuils, mat)

            for i_seuil in range(nb_seuils):
                moy_deg[i_seuil] += tmp_dg[i_seuil]
                moy_nb_cl[i_seuil] += tmp_nb_cl[i_seuil]
                moy_taille[i_seuil] += tmp_taille[i_seuil]
                moy_densite[i_seuil] += tmp_densite[i_seuil]

                shuf_nb_cl[i_seuil] += tmp2_nb_cl[i_seuil]
                shuf_taille[i_seuil] += tmp2_taille[i_seuil]
                shuf_densite[i_seuil] += tmp2_densite[i_seuil]

    moy_deg = [x / nb_exp for x in moy_deg]
    moy_nb_cl = [x / nb_exp for x in moy_nb_cl]
    moy_taille = [x / nb_exp for x in moy_taille]
    moy_densite = [x / nb_exp for x in moy_densite]

    shuf_nb_cl = [x / nb_exp for x in shuf_nb_cl]
    shuf_taille = [x / nb_exp for x in shuf_taille]
    shuf_densite = [x / nb_exp for x in shuf_densite]

    return all_values, moy_deg, moy_nb_cl, moy_taille, moy_densite, shuf_nb_cl, shuf_taille, shuf_densite


def metriques_mozart(nb_seuils, nb_reps, taux_mutation):
    """
    :param nb_seuils:
    :param nb_reps: Combien de fois on duplique la séquence de notes
    :param taux_mutation: Entre 0 et 1
    :return:
    """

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
    nb_frag_alea = 1
    nb_fragments = 10 * nb_reps
    nb_shuf = 100

    melodie = music21.converter.parse(mozart_path)
    hauteurs, durees, duree_tot = ioMelodie.sequence_notes_and_rests(melodie, 0)

    h_min = min(hauteurs)
    h_max = max(hauteurs)

    # Répétition du morceau
    hauteurs = hauteurs * nb_reps
    durees = durees * nb_reps
    duree_tot = duree_tot * nb_reps

    tmp = fragmentation_mozart[1:]
    tmp = [tmp[i % len(tmp)] + tmp[-1] * (i // len(tmp)) for i in range(nb_reps * len(tmp))]
    fragmentation_mozart = [0] + tmp

    # Mutation des hauteurs de notes
    pos = random.sample(range(len(hauteurs)), int(taux_mutation * len(hauteurs)))

    for i_pos in pos:
        hauteurs[i_pos] = random.randint(h_min, h_max)

    # L1 - tests compo_connx
    matrice_l1 = init_L1(hauteurs, durees, fragmentation_mozart)
    maxi_l1 = np.amax(matrice_l1)
    nom = "mozart_l1_connx_"

    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_compos_connexes(matrice_l1, nb_seuils)
    plot_1(output_path + nom[0:-6] + "distrib_thq", matrice_l1, nb_seuils, liste_degres)
    plot_2(output_path + nom + "thq_init", maxi_l1, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)
    liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_moy_shuffle_connx(nb_shuf, nb_seuils, matrice_l1)
    plot_2(output_path + nom + "thq_shuffleMoy", maxi_l1, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)

    all_values, moy_deg, moy_nb_cl, moy_taille, moy_densite, shuf_nb_cl, shuf_taille, shuf_densite =\
        metriques_frag_alea_mozart(nb_frag_alea, nb_shuf, nb_seuils, nb_fragments, "l1", "connx", hauteurs, durees)
    plot_1_alea(output_path + nom[0:-6] + "distrib_alea_connx", all_values, nb_seuils, moy_deg)
    plot_2(output_path + nom + "alea_init", max(all_values), nb_seuils, moy_nb_cl, moy_taille, moy_densite)
    plot_2(output_path + nom + "alea_shuffleMoy", max(all_values), nb_seuils, shuf_nb_cl, shuf_taille, shuf_densite)

    # L1 - tests dclustr
    nom = "mozart_l1_dclustr_"
    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_dclustr(matrice_l1, nb_seuils)
    plot_2(output_path + nom + "thq_init", maxi_l1, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)
    liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_moy_shuffle_dclustr(nb_shuf, nb_seuils, matrice_l1)
    plot_2(output_path + nom + "thq_shuffleMoy", maxi_l1, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)

    all_values, moy_deg, moy_nb_cl, moy_taille, moy_densite, shuf_nb_cl, shuf_taille, shuf_densite = \
        metriques_frag_alea_mozart(nb_frag_alea, nb_shuf, nb_seuils, nb_fragments, "l1", "dclustr", hauteurs, durees)
    plot_1_alea(output_path + nom[0:-8] + "distrib_alea_dclustr", all_values, nb_seuils, moy_deg)
    plot_2(output_path + nom + "alea_init", max(all_values), nb_seuils, moy_nb_cl, moy_taille, moy_densite)
    plot_2(output_path + nom + "alea_shuffleMoy", max(all_values), nb_seuils, shuf_nb_cl, shuf_taille, shuf_densite)

    # L2 - tests compo_connx
    matrice_l2 = init_L2(hauteurs, durees, fragmentation_mozart)
    maxi_l2 = np.amax(matrice_l2)
    nom = "mozart_l2_connx_"

    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_compos_connexes(matrice_l2, nb_seuils)
    plot_1(output_path + nom[0:-6] + "distrib_thq", matrice_l2, nb_seuils, liste_degres)
    plot_2(output_path + nom + "thq_init", maxi_l2, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)
    liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_moy_shuffle_connx(nb_shuf, nb_seuils, matrice_l2)
    plot_2(output_path + nom + "thq_shuffleMoy", maxi_l2, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)

    all_values, moy_deg, moy_nb_cl, moy_taille, moy_densite, shuf_nb_cl, shuf_taille, shuf_densite = \
        metriques_frag_alea_mozart(nb_frag_alea, nb_shuf, nb_seuils, nb_fragments, "l2", "connx", hauteurs, durees)
    plot_1_alea(output_path + nom[0:-6] + "distrib_alea_connx", all_values, nb_seuils, moy_deg)
    plot_2(output_path + nom + "alea_init", max(all_values), nb_seuils, moy_nb_cl, moy_taille, moy_densite)
    plot_2(output_path + nom + "alea_shuffleMoy", max(all_values), nb_seuils, shuf_nb_cl, shuf_taille, shuf_densite)

    # L2 - tests dclustr
    nom = "mozart_l2_dclustr_"
    liste_degres, liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_seuil_progressif_dclustr(matrice_l2, nb_seuils)
    plot_2(output_path + nom + "thq_init", maxi_l2, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)
    liste_nb_compos, liste_densite_moy, liste_taille_moy = metriques_moy_shuffle_dclustr(nb_shuf, nb_seuils, matrice_l2)
    plot_2(output_path + nom + "thq_shuffleMoy", maxi_l2, nb_seuils, liste_nb_compos, liste_taille_moy, liste_densite_moy)

    all_values, moy_deg, moy_nb_cl, moy_taille, moy_densite, shuf_nb_cl, shuf_taille, shuf_densite = \
        metriques_frag_alea_mozart(nb_frag_alea, nb_shuf, nb_seuils, nb_fragments, "l2", "dclustr", hauteurs, durees)
    plot_1_alea(output_path + nom[0:-8] + "distrib_alea_dclustr", all_values, nb_seuils, moy_deg)
    plot_2(output_path + nom + "alea_init", max(all_values), nb_seuils, moy_nb_cl, moy_taille, moy_densite)
    plot_2(output_path + nom + "alea_shuffleMoy", max(all_values), nb_seuils, shuf_nb_cl, shuf_taille, shuf_densite)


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

if __name__ == "__main__":

    metriques_mozart(100, 3, 0)
    #metriques_uniforme(100)

    #mozart_path = "/home/user/Documents/Stage-AlgoMus/app/data/input/Mozart_Fragments.mxl"
    #melodie = music21.converter.parse(mozart_path)
    #hauteurs, durees, duree_tot = ioMelodie.sequence_notes_and_rests(melodie, 0)

