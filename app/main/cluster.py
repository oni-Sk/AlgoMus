import numpy as np
import networkx as nx

import matplotlib.pyplot as plt

def init_uniform(nb_sommets, poids_max):
    """
    Matrice avec poids aléatoires
    Diagonale à 0
    Symmétrique

    :return:
    """
    a = np.random.rand(nb_sommets, nb_sommets) * poids_max
    return np.tril(a, k=-1) + np.tril(a, k=-1).T


def dclustr(m):

    g = nx.Graph(m)
    candidats, pre_selection, seed, clusters = list(), list(), list(), list()
    couverture, degre, intra_sim, pertinence, linked = dict(), dict(), dict(), dict(), dict()
    isoles = list()
    # Nettoyage : Ajout des sommets isolés à a la solution puis suppression du sommet dans le graphe
    for node in nx.nodes(g):
        if len(list(nx.all_neighbors(g, node))) == 0:
            cluster = list()
            cluster.append(node)
            clusters.append(cluster)
            isoles.append(node)
        else:
            couverture[node] = 0
            degre[node] = len(list(nx.all_neighbors(g, node)))

    for node in isoles:
        g.remove_node(node)

    # Calcul de Approx_Intra_Sim
    for node in nx.nodes(g):

        somme = sum([g[node][adj]["weight"] for adj in nx.all_neighbors(g, node)])
        intra_sim[node] = somme / degre[node]

    # Calcul de la pertinence
    # Pertinence = 0 -> pré_sélection // Sinon -> candidats
    for node in nx.nodes(g):

        pertinence[node] = 0

        density = len([adj for adj in nx.all_neighbors(g, node) if degre[node] >= degre[adj]])
        # on utilise <= et non >= pour intra_sim contrairement à l'article car notre sim est une distance
        compactness = len([adj for adj in nx.all_neighbors(g, node) if intra_sim[node] <= intra_sim[adj]])

        pertinence[node] = (density + compactness) / 2 * degre[node]

        # Candidats et pré_sélection
        if pertinence[node] > 0:
            candidats.append(node)

    # Première couverture du graphe, candidats les plus pertinents -> pré-sélection
    candidats.sort(key=lambda x: pertinence[x], reverse=True)
    pre_selected = False
    for candidat in candidats:

        if couverture[candidat] == 0:
            pre_selection.append(candidat)
            pre_selected = True
        else:
            for adj in nx.all_neighbors(g, candidat):
                if couverture[adj] == 0:
                    pre_selection.append(candidat)
                    pre_selected = True
                    break

        if pre_selected:
            couverture[candidat] += 1
            for adj in nx.all_neighbors(g, candidat):
                couverture[adj] += 1

    # Suppression de la pré-sélection les sommets non-utiles
    pre_selection.sort(key=lambda x: degre[x], reverse=True)
    traites = pre_selection.copy()

    for node in pre_selection:

        linked[node] = list()
        for adj in nx.all_neighbors(g, node):

            if (adj in pre_selection) and (adj not in traites):

                adj_shared = len([x for x in nx.all_neighbors(g,adj) if couverture[x] > 1])
                if adj_shared > degre[adj] - adj_shared:
                    traites.append(adj)
                    for adj2 in nx.all_neighbors(g, adj):
                        if couverture[adj2] == 1:
                            linked[node].append(adj2)
                else:
                    traites.append(adj)

        seed.append(node)

    # Construction des clusters
    for node in seed:

        cluster = list()
        cluster.append(node)

        for adj in nx.all_neighbors(g, node):
            cluster.append(adj)

        for link in linked[node]:
            cluster.append(link)

        clusters.append(cluster)

    return clusters


if __name__ == "__main__":

    g_mat = init_uniform(5, 1)
    g_cut = (g_mat <= 0.9) * g_mat


    G = nx.Graph(g_cut)
    pos = nx.spring_layout(G)

    nx.draw_networkx_nodes(G, pos, node_size=700)
    nx.draw_networkx_edges(G, pos, edgelist=G.edges(data=True), width=2)
    nx.draw_networkx_labels(G, pos, font_size=20, font_family="sans-serif")

    labels = nx.get_edge_attributes(G, 'weight')
    for k in labels.keys():
        labels[k] = str(labels[k])[:4]
    nx.draw_networkx_edge_labels(G, pos, edge_labels=labels, font_size=8, font_family="sans-serif")

    plt.axis("off")
    plt.show()
