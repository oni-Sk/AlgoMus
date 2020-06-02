from music21 import *
from fractions import Fraction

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


def sequence(partition, portee):
    """

    :param nom_fichier:
    :return:
    """
    res = list()

    listeNotes = partition.parts[portee].recurse().notes

    for i_note in listeNotes:

        if i_note.tie:

            if i_note.tie.type == "start":
                tie_note = i_note
            elif i_note.tie.type == "continue":
                tie_note.quarterLength += i_note.quarterLength
            else:
                tie_note.quarterLength += i_note.quarterLength
                res.append(note_to_text(tie_note))

        else:
            res.append(note_to_text(i_note))

    return res


def sequence_notes_and_rests(partition, portee):
    """

        :param nom_fichier:
        :return: retourne séquence pitch / duration, pitch = 0 si rest
        """
    hauteurs, durees = list(), list()
    duree_tot = 0

    liste = partition.parts[portee].recurse().notesAndRests

    rest_duration = 0

    for i_elt in liste:

        if i_elt.isRest:
            rest_duration += i_elt.quarterLength

        elif i_elt.isNote:

            if rest_duration != 0:
                hauteurs.append(0)
                durees.append(rest_duration)
                duree_tot += rest_duration
                rest_duration = 0

            if i_elt.tie:

                if i_elt.tie.type == "start":
                    tie_note = i_elt
                elif i_elt.tie.type == "continue":
                    tie_note.quarterLength += i_elt.quarterLength
                else:
                    tie_note.quarterLength += i_elt.quarterLength
                    hauteurs.append(tie_note.pitch.midi)
                    durees.append(tie_note.quarterLength)
                    duree_tot += tie_note.quarterLength
            else:
                hauteurs.append(i_elt.pitch.midi)
                durees.append(i_elt.quarterLength)
                duree_tot += i_elt.quarterLength

    if rest_duration != 0:
        hauteurs.append(0)
        durees.append(rest_duration)
        duree_tot += rest_duration

    return hauteurs, durees, duree_tot


def proportions_transitions(seq):
    """

    :return:
    """

    proportions = {}
    transitions = {}

    for i in range(len(seq) - 1):

        # Nouvel objet rencontré
        if seq[i] not in proportions:
            proportions[seq[i]] = 1
            transitions[seq[i]] = set()
        else:
            proportions[seq[i]] += 1

        transitions[seq[i]].add(seq[i + 1])

    # Traitement du dernier objet
    if seq[-1] not in proportions:
        proportions[seq[-1]] = 1
        transitions[seq[-1]] = set()
    else:
        proportions[seq[-1]] += 1

    # Proportions entre 0 et 1
    for objet in proportions.keys():
        proportions[objet] = proportions[objet] / len(seq)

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
