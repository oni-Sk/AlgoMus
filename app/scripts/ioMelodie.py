from music21 import *
from fractions import Fraction
from pprint import pprint

import os

def note_to_text(n):
    """

    :param n:
    :return:
    """
    note_str = ""

    pitch_name = n.pitch.nameWithOctave

    if isinstance(n.duration, Fraction):
        duration_name = str(n.duration.quarterLength.numerator) \
                        + "/" + str(n.duration.quarterLength.denominator)
    else:
        #float
        duration_name = str(n.duration.quarterLength)


    note_str = pitch_name + "_" + duration_name

    return note_str


def text_to_note(note_str):
    """

    :param note_str:
    :return:
    """
    n = note.Note()

    infos_notes = note_str.split("_")
    n.pitch.nameWithOctave = infos_notes[0]

    if "/" in infos_notes[1]:
        # fractions.Fraction
        frac = infos_notes[1].split("/")
        n.duration.quarterLength = Fraction(int(frac[0]), int(frac[1]))
    else:
        #float
        n.duration.quarterLength = float(infos_notes[1])

    return n


def proportions_transitions(partition, portee):
    """

    :return:
    """

    proportions = {}
    transitions = {}

    # Accès aux notes de la portée
    listeNotes = partition.parts[portee].recurse().notes
    for i in range(len(listeNotes) - 1):

        note_str_i = note_to_text(listeNotes[i])
        note_str_suiv = note_to_text(listeNotes[i + 1])
        # Nouvel objet rencontré
        if note_str_i not in proportions:
            proportions[note_str_i] = 1
            transitions[note_str_i] = set()
        else:
            proportions[note_str_i] += 1

        transitions[note_str_i].add(note_str_suiv)

    # Traitement du dernier objet
    note_str_fin = note_to_text(listeNotes[len(listeNotes) - 1])
    if note_str_fin not in proportions:
        proportions[note_str_fin] = 1
        transitions[note_str_fin] = set()
    else:
        proportions[note_str_fin] += 1

    # Proportions entre 0 et 1
    for objet in proportions.keys():
        proportions[objet] = proportions[objet] / len(listeNotes)

    return proportions, transitions

def get_metadonnees(invention, voix):
    """

    :param partition:
    :return:
    """
    metadonnees = {}

    mesure1voix1 = invention.parts[0].measures(0, 1).flat
    if voix == 0:
        mesure = mesure1voix1
    else:
        mesure = invention.parts[voix].measures(0, 1).flat

    metadonnees["nom"] = invention.metadata.title
    metadonnees["tempo"] = mesure1voix1.getElementsByClass(tempo.MetronomeMark).elements[0]
    metadonnees["armure"] = mesure.getElementsByClass(key.KeySignature).elements[0]
    metadonnees["indicMesure"] = mesure.getElementsByClass(meter.TimeSignature).elements[0]

    return metadonnees

def generationMelodie(metadonnees, nom_musique, chemin_fichier, sequence_sommets, etiquetage):
    """

    :return:
    """
    sequence = [etiquetage[sommet] for sommet in sequence_sommets]
    melodie = stream.Stream()

    melodie.insert(0, metadata.Metadata())
    melodie.metadata.title = nom_musique
    melodie.metadata.composer = metadonnees["nom"]

    melodie.insert(0, metadonnees["tempo"])
    melodie.insert(0, metadonnees["armure"])
    melodie.insert(0, metadonnees["indicMesure"])

    for objet in sequence:
        n = text_to_note(objet)
        melodie.append(n)

    melodie.write("musicxml", chemin_fichier)

if __name__ == '__main__':

    invention = converter.parse("/home/sonny/Bureau/Depot/output2-Fire/Hypercube5/J.S._Bach_Invention_No_3_in_D_Major/voix1/solution27.musicxml")

    count = 0
    trouves = []
    for n in invention.parts[0].flat.notes:
        if note_to_text(n) not in trouves:
            count += 1
            trouves.append(note_to_text(n))
    print(count)
