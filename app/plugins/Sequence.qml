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
       
       QProcess {
        id: proc
      }
      
      // Génère une liste d'objets
      function sequence() {
            
            var cursor = curScore.newCursor()
            var fichierNonFini = true
            var liste = []
            var i = 0

            cursor.rewind(0)
            
            //cursor.element === Element.CHORD donc on peut aller voir les notes
            //On veut 3 durées : < noire (court) / noire (standard) / > noire (long)
            while(fichierNonFini && cursor.element.notes) {
            
                  liste[i] = cursor.element.notes[0].pitch + "-" + cursor.element.duration.str 
                  fichierNonFini = cursor.next()
                  i++
            }
            return liste;
      }
      
      function rapport(seq) {

            var nomFichierSequence = "HappyBirthday"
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
            
            pythonScript()
            
            Qt.quit()
      }
} 
