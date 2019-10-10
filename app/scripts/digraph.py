from random import random, choice
import shutil
import graphviz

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

        Attention liste prédécesseurs des sommets non construites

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
            2, 2
        )

        i = 1
        somme = k2
        while i < dim:
            somme = Digraph.sommeCartesienne(somme, k2, sep='')
            i += 1

        return somme


    @staticmethod
    def lineDigraph(digraph, getNom=(lambda x,y: x + '.' + y)):
        """
        Construction du Line Digraph (graphe représentatif des arcs) :

        Les arcs du graphe d'origine sont les sommets du line digraph
        On ajoute un arc entre deux sommets line digraph si les arcs qu'ils représentent se suivent dans le graphe d'origine.

        :param digraph:
        :param getNom: fonction pour étiquetter les arcs à partir des étiquettes sur les sommets
        :return:
        """
        # On incrémente le nombre d'arcs au fur et à mesure qu'on les ajoute au line digraph
        lineDg = Digraph({}, {}, digraph.nbArcs, 0)

        for s1 in digraph.suiv:
            for s2 in digraph.suiv[s1]:
                lineDg.suiv[getNom(s1, s2)] = list()
                lineDg.prec[getNom(s1, s2)] = list()

        for s1 in digraph.suiv:
            for s2 in digraph.suiv[s1]:
                for s3 in digraph.suiv[s2]:
                    lineDg.suiv[getNom(s1, s2)].append(getNom(s2, s3))
                    lineDg.prec[getNom(s2, s3)].append(getNom(s1, s2))
                    lineDg.nbArcs += 1

        return lineDg


    @staticmethod
    def makeDeBruijn(k=1, n=1):
        """
        Bug si k >= 10 car on dépasse deux caractères par lettre de l'alphabet
        Alphabet A : {0, 1, ... , k-1}

        Les sommets sont étiquetés de mots dans A* de taille n
        Il existe un arc entre deux mots si le suffixe de taille n-1 du premier est égal au préfixe de taille n-1 du second.

        B(k,1) = Graphe orienté complet avec boucles
        B(k, n+1) = LineDigraph( B(k, n) )

        :param k: Taille de l'alphabet
        :param n: Taille des mots
        :return:
        """

        # B(k, 1)
        deBruijn = Digraph({}, {}, k, k*k)

        for sommet in map(lambda x: str(x), range(k)):
            deBruijn.suiv[sommet] = list(map(lambda x: str(x), range(k)))
            deBruijn.prec[sommet] = list(map(lambda x: str(x), range(k)))

        # Itération de line digraph
        for i in range(1, n):
            deBruijn = Digraph.lineDigraph(deBruijn, lambda x,y: x[:1] + y)

        return deBruijn


    @staticmethod
    def makeRandomOnOff(nbSommets, degre1, degre2, p, q):
        """
        Génération aléatoire d'un graphe sur le principe d'un modèle On/Off.

        Le modèle On/Off est une chaîne de Markov a deux états :
        L'état 1 a une probabilité p de boucler et 1 - p de passer à l'état 2.
        L'état 2 a une probabilité q de boucler et 1 - q de passer à l'état 1.

        La méthode génère un graphe de nbSommets  dont les sommets sont étiquetés de 0 à nbSommets - 1 :
        Pour le premier sommet on démarre dans l'état 1.
        1) Pour chaque sommet du graphe on crée un arc avec la probabilité (degre1 / nbSommets)
            Ainsi, le degré sortant moyen d'un sommet dans l'état 1 est degre1
        2) On tire une valeur aléatoire uniformément dans [0, 1]
        3) Si elle est inférieure à p on reste dans l'état 1 sinon on bascule dans l'état 2
        4) On réitère pour le sommet suivant (étape 1) dans le nouvel état

        Même principe pour l'état 2 avec degre2 et probabilité q pour le changement d'état.

        5) On contrôle la forte connexité, on crée un circuit entre les composantes fortement connexes

        :param nbSommets: Nombre de sommets du graphe généré
        :param degre1: espérance degre1 pour le degré sortant du sommet dont on génère les transitions
        :param degre2: espérance degre2 pour le degré sortant du sommet dont on génère les transitions
        :param p:
        :param q:
        :return:
        """

        graphe = Digraph({}, {}, nbSommets, 0)
        probaDegre = [degre1 / nbSommets, degre2 / nbSommets]
        probaEtat = [p, q]
        etat = 0

        for i in range(nbSommets):
            graphe.suiv[str(i)] = list()
            graphe.prec[str(i)] = list()

        for i in range(nbSommets):

            # Génération transitions du sommet i
            for j in range(nbSommets):
                test = random()
                if test <= probaDegre[etat]:
                    graphe.suiv[str(i)].append(str(j))
                    graphe.prec[str(j)].append(str(i))
                    graphe.nbArcs += 1

            # Changement d'état
            test = random()
            if test > probaEtat[etat]:
                etat = 1 - etat

        return graphe


    @staticmethod
    def makeChemin(nbSommets):
        """
        Génération d'un chemin.

        :param nbSommets:
        :return:
        """

        graphe = Digraph({}, {}, nbSommets, nbSommets - 1)

        for i in range(nbSommets):
            graphe.suiv[str(i)] = list()
            graphe.prec[str(i)] = list()

        for i in range(nbSommets - 1):
            graphe.suiv[str(i)].append(str(i + 1))
            graphe.prec[str(i + 1)].append(str(i))

        return graphe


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

    def reset(self):
        """

        :return:
        """
        for sommet in list(self.suiv):
            del self.suiv[sommet]
        del self.suiv

        for sommet in list(self.prec):
            del self.prec[sommet]
        del self.prec

        del self.nbArcs
        del self.nbSommets

    def listeSommets(self):
        """
        Retourne la liste des sommets du graphe

        :return: type list, liste des sommets
        """
        return self.suiv.keys()

    def ensembleArcsIncidents(self, sommet):
        """
        Retourne l'ensemble des voisins de sommet.

        :param sommet: nom du sommet
        :return: type set, ensemble des voisins de sommet
        """
        ens = set()

        for succ in  self.suiv[sommet]:
            ens.add((sommet, succ))

        for pred in self.prec[sommet]:
            ens.add((pred, sommet))

        return ens

    def importer(self, nomFichier):
        """
        Réinitialisation à partir d'un fichier.
        Format du fichier à décrire.

        :param fichier: Nom du fichier
        :return: void
        """
        self.reset()
        self.__init__()

        digraphFile = open(nomFichier, "rt")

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
                    self.prec[tmp[i]] = list()

                self.prec[tmp[i]].append(tmp[0])

        digraphFile.close()

    def exporter_suiv(self, nomFichier):
        """
        Sauvegarde du graphe dans un fichier

        :param fichier: Nom du fichier
        :return: void
        """
        digraphFile = open(nomFichier, "wt")
        digraphFile.write(str(self.nbSommets) + "\n")
        digraphFile.write(str(self.nbArcs) + "\n")

        for sommet in self.suiv:
            ligne = sommet
            ligne += " " + str(len(self.suiv[sommet]))
            for successeur in self.suiv[sommet]:
                ligne += " " + successeur
            digraphFile.write(ligne + "\n")

        digraphFile.close()

    def render(self, nomGraphe):
        """
        Affichage du graphe avec la librairie graphviz

        :return:
        """
        dot = graphviz.Digraph(engine='sfdp')
        dot.attr('graph', overlap="scale")

        for sommet in self.listeSommets():
            dot.node(sommet)

        for sommet in self.listeSommets():
            for suivant in self.suiv[sommet]:
                dot.edge(sommet, suivant)

        dot.render(filename=nomGraphe, directory='/home/sonny/Documents/Stage-AlgoMus/app/data/viz/', format='png')

    def distributionDegreSortant(self):
        """
        Calcule la distribution des degrés sortants des sommets.

        :return:
        """
        distrib = [0] * self.nbSommets

        for sommet in self.suiv:
            distrib[len(self.suiv[sommet])] += 1

        return distrib

    def parcoursProfondeurSuffixe(self):
        """
        Retourne la liste des sommets dans l'ordre suffixe.

        -1 est une valeur interdite pour les sommets
        :return:
        """
        marquage = []
        suffixe = []

        def explorer(graphe, sommet):
            marquage.append(sommet)
            for successeur in self.suiv[sommet]:
                if successeur not in marquage:
                    explorer(graphe, successeur)
            suffixe.append(sommet)

        for sommet in self.suiv:
            if sommet not in marquage:
                explorer(self, sommet)

        return suffixe

    def forteConnexite(self):
        """
        Variante Algo de Kosaraju

        On ajoute un arc entre chaque compo fortement connexe pour créer un circuit
        Le graphe devient fortement connexe

        :return:
        """
        ordreSuffixe = self.parcoursProfondeurSuffixe()

        marquage = []

        def explorer(graphe, sommet):
            marquage.append(sommet)
            for successeur in self.prec[sommet]:
                if successeur not in marquage:
                    explorer(graphe, successeur)

        i = 0
        nouveauxArcs = []
        for sommet in reversed(ordreSuffixe):

            if sommet not in marquage:
                if i == 0:
                    premierSommet = sommet
                else:
                    nouveauxArcs.append([ancienneCompo, sommet])
                ancienneCompo = sommet
                explorer(self, sommet)
            i += 1

        if i > 1:
            nouveauxArcs.append([ancienneCompo, premierSommet])
            for arc in nouveauxArcs:
                if arc[1] not in self.suiv[arc[0]]:
                    self.suiv[arc[0]].append(arc[1])
                    self.prec[arc[1]].append(arc[0])
                    self.nbArcs += 1
