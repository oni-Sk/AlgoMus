from music21 import *
import random

def melodieAlea():
    """

    :return:
    """
    melodie = stream.Stream()

    names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    duration = ["half", "quarter", "eighth"]

    for i in range(11):
        n = note.Note()
        n.pitch.nameWithOctave = random.choice(names) + "5"
        n.duration.type = random.choice(duration)
        melodie.append(n)

    melodie.show()

def lectureMelodie():
    """

    :return:
    """
    pass

def generationMelodie():
    """

    :return:
    """
    pass

if __name__ == '__main__':


