import QtQuick 2.0
import MuseScore 3.0
import FileIO 3.0

MuseScore {
      menuPath: "Plugins.Sequence"
      description: "Construction d'une pc séquence à partir d'une mélodie."
      version: "1.0"

      FileIO {
        id: sequenceFile
        source: "/home/sonny/Documents/Stage-AlgoMus/app/data/sequences/"
        onError: console.log("Erreur Fichier")
       }
       
      // Génère une liste d'objets
      function sequence() {
            
            var cursor = curScore.newCursor()
            var fichierNonFini = true
            var liste = []
            var i = 0

            cursor.voice    = 0;
            cursor.staffIdx = 0;
            cursor.rewind(Cursor.SCORE_START)
            
            //cursor.element === Element.CHORD donc on peut aller voir les notes
            //On veut 3 durées : < noire (court) / noire (standard) / > noire (long)
            while(cursor.segment) {
                  
                  var e = cursor.element
                  if(e.type === Ms.ElementType.CHORD) {
                        liste[i] = e.notes[0].pitch + "-" + e.duration.str
                        cursor.next()
                        i++
                  }
                  else if(e.type === Ms.ElementType.REST) {
                        liste[i] = "s-" + e.duration.str
                        cursor.next()
                        i++
                  }
            }
            return liste;
      }
      
      function rapport(seq) {

            var nomFichierSequence = "CristoVai"
            sequenceFile.setSource(sequenceFile.source + nomFichierSequence)

            sequenceFile.write(seq);
      }
      
      function pythonScript() {
            proc.start("python3 /home/sonny/Documents/StageAlgoMus/app/scripts/main.py")
            var val = proc.waitForFinshed(30000);
            
            if(val) {
                  console.log(proc.readAllStandardOutput());
            }
      }

      onRun: {
      
            var seq = sequence()
            rapport(seq)
            
            Qt.quit()
      }
} 
