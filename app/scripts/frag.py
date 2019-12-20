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

    sommets = set()
    couleurs = ["blue", "black", "red"]
    i_couleur = 0
    i_note_str = 0

    taille_sseq = 0
    tailles_sseqs = []

    rouge_count1 = 0
    rouge_count2 = 0
    rouge_en_cours = False
    rouge_suite = 0

    frag_counts = []

    while i_note_str < len(sequence):
        i_note = ioMelodie.text_to_note(sequence[i_note_str])

        # A) Nouveau fragment : on cherche parmi tous les sommets
        if sommets == set():

            for i_sommet in graphe.listeSommets():

                if sequence[i_note_str] == etiquetage[i_sommet]:
                    sommets.add(i_sommet)

            # i) La note existe : début d'un nouveau fragment
            if sommets != set():
                i_note.style.color = couleurs[i_couleur]
                taille_sseq = 1
                rouge_en_cours = False
                note_debut_frag = i_note
                frag_count = len(sommets)

            # ii) La note n'existe pas : pas de fragment
            else:
                i_note.style.color = couleurs[-1]

                if not rouge_en_cours:
                    rouge_count2 += rouge_suite * rouge_suite

                    rouge_en_cours = True
                    rouge_suite = 1
                else:
                    rouge_suite += 1

                rouge_count1 += 1

            melodie.append(i_note)
            i_note_str += 1

        # B) On prolonge un fragment en court
        #    On cherche parmi les successeurs des sommets mémorisés
        else:

            sommets_suiv = set()
            for i_sommet in list(sommets):
                for successeur in graphe.suiv[i_sommet]:
                    if sequence[i_note_str] == etiquetage[successeur]:
                        sommets_suiv.add(successeur)

            # i) La note existe : on prolonge le fragment
            if sommets_suiv != set():
                i_note.style.color = couleurs[i_couleur]
                sommets = sommets_suiv.copy()
                melodie.append(i_note)
                i_note_str += 1
                taille_sseq += 1
                frag_count += len(sommets)

            # ii) La note n'existe pas : on termine le fragment
            else:
                i_couleur = 1 - i_couleur
                tailles_sseqs.append(taille_sseq)
                frag_counts.append(frag_count / taille_sseq)
                note_debut_frag.lyric = str(frag_count / taille_sseq)[:5]
                sommets = set()

    melodie.write("musicxml", chemin_fichier)

    return rouge_count1, rouge_count2, sum(tailles_sseqs) / len(tailles_sseqs), sum(frag_counts) / len(frag_counts)