from pprint import pprint


class Sommet:
    """
    Sommet d'un graphe orienté

    À définir pour gagner en mémoire et complexité.
    Idée :
    _ Possibilité attribuer une couleur
    _ Modif du sommet automatiquement màj sur toutes les réfs dans le graphe

    Refactor la classe Digraph après implem de Sommet
    """
    pass


class Digraph:
    """Graphe orienté"""

    @staticmethod
    def sommeCartesienne(digraph1, digraph2, sep='.'):
        """
        Somme cartésienne de deux graphes :

        À définir

        - On crée digraph2.nbSommets copies du graphe digraph1
        - A chaque sommet de digraph2 on associe une copie créée
            ainsi les ID des sommets seront 'idSommetGraphe1' + sep + 'idSommetGraphe2'
        - On lie deux sommets de deux copies différentes ssi :
            Même idSommetGraphe1 ET les idSommetsGraphe2 sont liés dans digraph2

        :param digraph1:
        :param digraph2:
        :param sep:
        :return:
        """
        somme = Digraph(
            {}, {},
            nbSommets=digraph1.nbSommets * digraph2.nbSommets,
            nbArcs=digraph1.nbArcs * digraph2.nbSommets
                   + digraph2.nbArcs * digraph1.nbSommets
        )

        for sommet1 in list(digraph1.suiv):
            for sommet2 in list(digraph2.suiv):
                somme.suiv[sommet1 + sep + sommet2] = \
                    list(map(lambda x: x + sep + sommet2, digraph1.suiv[sommet1])) \
                    + list(map(lambda x: sommet1 + sep + x, digraph2.suiv[sommet2]))

        return somme

    @staticmethod
    def makeHypercube(dim=1):
        """
        Soit Hyp(n) l'hypercube orienté symétrique de dimension n >= 1,
        Soit K2 le graphe complet orienté symétrique sans boucle à deux sommets,

            - Hyp(1) = K2
            - Hyp(n + 1) = Hyp(n) + K2

        Où + désigne la somme cartésienne entre deux graphes orientés.

        :return: Digraph, hypercube de dimension dim.
        """
        k2 = Digraph(
            {'0': list('1'), '1': list('0')},
            {'0': list('1'), '1': list('0')},
            2, 1
        )

        i = 1
        somme = k2
        while i < dim:
            somme = Digraph.sommeCartesienne(somme, k2, sep='')
            i += 1

        return somme

    def __init__(self, suiv={}, prec={}, nbSommets=0, nbArcs=0):
        """
        Pour les perfs mémoire : contrôler si l'on utilise que suiv ou que prec
        Le choix doit s'appuyer sur les algorithmes de manipulation du graphe

        Arcs en doublons et boucles acceptées => Hypergraphe non simple.

        :var suiv: Type List, liste de successeurs.
        :var prec: Type List, liste de prédécesseurs.
        """
        self.suiv = suiv
        self.prec = prec

        self.nbSommets = nbSommets
        self.nbArcs = nbArcs

    def importer(self, fichier):
        """
        Réinitialisation à partir d'un fichier.
        Format du fichier à décrire.

        :param fichier: Nom du fichier
        :return: void
        """
        self.__init__()

        digraphFile = open(fichier, "rt")

        self.nbSommets = int(digraphFile.readline())
        self.nbArcs = int(digraphFile.readline())

        # idSommet nbSuccesseurs idSuccesseur1 idSuccesseur2 ...
        for ligne in digraphFile.read()\
                                .splitlines():

            tmp = ligne.split()
            self.suiv[tmp[0]] = list()

            for i in range(2, 2 + int(tmp[1])):
                # tmp[i] successeur de tmp[0]
                self.suiv[tmp[0]].append(tmp[i])

                # tmp[0] prédécesseur de tmp[i]
                if tmp[i] not in self.prec:
                    self.prec[tmp[i]] = list(tmp[0])
                else:
                    self.prec[tmp[i]].append(tmp[0])

    def exporter(self, fichier):
        """
        Sauvegarde du graphe dans un fichier

        :param fichier: Nom du fichier
        :return: void
        """
        pass


if __name__ == '__main__':

    g = Digraph.makeHypercube(5)
    pprint(g.suiv)

