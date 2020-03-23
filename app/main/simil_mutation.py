import music21

import ioMelodie
import fragmentation


if __name__ == '__main__':

    melodie = music21.converter.parse("/home/user/Bureau/Stage-AlgoMus/app/data/input/Au_clair_silences.mxl")
    hauteurs, durees, duree_tot = ioMelodie.sequence_notes_and_rests(melodie, 0)