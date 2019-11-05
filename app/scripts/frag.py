import music21
import json

import ioMelodie
import digraph


def fragmentation(chemin_fichier, nom_fichier, metadonnees, sequence, graphe, etiquetage):
    """

    :param partition:
    :param portee:
    :param graphe:
    :param etiquetage:
    :return:
    """
    melodie = music21.stream.Stream()

    melodie.insert(0, music21.metadata.Metadata())
    melodie.metadata.title = nom_fichier
    melodie.metadata.composer = metadonnees["nom"]

    melodie.insert(0, metadonnees["tempo"])
    melodie.insert(0, metadonnees["armure"])
    melodie.insert(0, metadonnees["indicMesure"])

    sommets = list()
    couleurs = ["blue", "black", "red"]
    i_couleur = 0
    i_note_str = 0

    while i_note_str < len(sequence):
        i_note = ioMelodie.text_to_note(sequence[i_note_str])

        # A) Nouveau fragment : on cherche parmi tous les sommets
        if sommets == []:

            for i_sommet in graphe.listeSommets():

                if sequence[i_note_str] == etiquetage[i_sommet]:
                    sommets.append(i_sommet)

            # i) La note existe : début d'un nouveau fragment
            if sommets != []:
                i_note.style.color = couleurs[i_couleur]
                i_note.lyric = str(len(sommets))

            # ii) La note n'existe pas : pas de fragment
            else:
                i_note.style.color = couleurs[-1]

            melodie.append(i_note)
            i_note_str += 1

        # B) On prolonge un fragment en court
        #    On cherche parmi les successeurs des sommets mémorisés
        else:

            sommets_suiv = list()
            for i_sommet in sommets:
                for successeur in graphe.suiv[i_sommet]:
                    if sequence[i_note_str] == etiquetage[successeur]:
                        sommets_suiv.append(successeur)

            # i) La note existe : on prolonge le fragment
            if sommets_suiv != []:
                i_note.style.color = couleurs[i_couleur]
                i_note.lyric = str(len(sommets_suiv))
                sommets = sommets_suiv.copy()
                melodie.append(i_note)
                i_note_str += 1

            # ii) La note n'existe pas : on termine le fragment
            else:
                i_couleur = 1 - i_couleur
                sommets = list()

    melodie.write("musicxml", chemin_fichier)


if __name__ == '__main__':

    invention = music21.converter.parse("/home/sonny/Documents/Stage-AlgoMus/app/data/input/inventions/J.S._Bach_Invention_No._13_in_A_Minor.mxl")
    seq = ioMelodie.sequence(invention, 0)

    etiq_fichier = open("/home/sonny/Documents/Stage-AlgoMus/app/data/output/Hypercube6/J.S._Bach_Invention_No._13_in_A_Minor/voix1/etiquetage0","r")
    etiquetage = json.load(etiq_fichier)

    graphe = digraph.Digraph()
    graphe.importer("/home/sonny/Documents/Stage-AlgoMus/app/data/input/graphes/Hypercube6")

    meta = ioMelodie.get_metadonnees(invention, 0)

    fragmentation(
        "Fragmentation Hypercube6 solution0",
        "/home/sonny/Documents/Stage-AlgoMus/app/data/output/test-frag.musicxml",
        meta,
        seq,
        graphe,
        etiquetage
    )
