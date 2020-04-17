import numpy as np
import networkx as nx

import matplotlib.pyplot as plt
import matplotlib.lines as mlines


from pprint import pprint


def init_random(nb_sommets, poids_max):
    """
    Matrice avec poids aléatoires
    Diagonale à 0
    Symmétrique

    :return:
    """
    a = np.random.rand(nb_sommets, nb_sommets) * poids_max
    return np.tril(a, k=-1) + np.tril(a, k=-1).T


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


def main():

    nb_seuils = 15
    nb_sommets = 100
    poids_max = 10

    g_mat = init_random(nb_sommets=nb_sommets, poids_max=poids_max)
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
    fig.savefig("/home/user/Documents/Stage-AlgoMus/app/data/output/metriques_cluster/test.png")
    plt.close(fig)


if __name__ == "__main__":

    main()
