import music21


if __name__ == '__main__':

    s = music21.corpus.parse('weber/concertino_clarinet.mxl')

    s.show()