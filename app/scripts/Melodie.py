sequenceFile = open("/home/sonny/Documents/Stage-AlgoMus/app/data/sequences/Invention1", "rt")

sequence = sequenceFile.readline().split(',')
print(len(sequence))
sequenceFile.close()