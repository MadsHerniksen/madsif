import curses
import threading
import time
from note import Note
from midiInfo import MidiInfo

class GridUI:
    # Nu-mpad → grid mapping
    KEY_MAP = {
        "KEY_KP7": (0, 0), "KEY_KP8": (0, 1), "KEY_KP9": (0, 2), "KEY_KPPLUS": (1, 3),
        "KEY_KP4": (1, 0), "KEY_KP5": (1, 1), "KEY_KP6": (1, 2), "KEY_KPMINUS": (0, 3),
        "KEY_KP1": (2, 0), "KEY_KP2": (2, 1), "KEY_KP3": (2, 2), "KEY_KPENTER": (3, 3),
        "KEY_KP0": (3, 1), "KEY_KPDOT": (3, 2), "KEY_KPSLASH": (2,3) , "KEY_KPASTERISK": (3,0)
    }

    Knup2 = {
        "KEY_MIN_INTERESTING", "KEY_VOLUMEDOWN", "KEY_VOLUMEUP"
    }
    
    knup1 = {
        "KEY_NUMLOCK", "KEY_SPACEC", "KEY_BACKSPACE"
    }

    def __init__(self, seq, go):
        self.grid = [[0 for _ in range(4)] for _ in range(4)]
        self.lock = threading.Lock()
        self.running = False
        self.COLORS = [1, 2, 3, 4]
        self.COLORS2 = [1, 2, 3, 4]
        self.last_input = ""
        self.heltal = 0
        self.vel = 0
        self.New = False
        self.seq = seq
        self.count = -1 
        self.steps = []
        self.stepDown = None
        self.midiInfo = MidiInfo()
        self.step = 0
        self.updateLys = False
        self.redNote = (0,0)
        self.tieToNote = (0,0)
        self.go = go
        self.knap2Down = False
        self.INs = self.seq.notesDown
        self.knop1ModesText = "Bar"
        self.knop1Modes = 0
        self.knop1ModesRed = False
        self.divTimes = ["1/16" ,"1/8T" ,"1/8", "1/4T", "1/4", "1/2T" , "1/2"]
        self.barToShow = 0
        self.blink = True
        # NYT: Flag der fortæller om skærmen skal opdateres
        self.skal_opdateres = True

    # ----------------------------
    # INPUT (fra evdev)
    # ----------------------------
    def handle_input(self, device, key, state):
        self.New = True
        self.last_input = key
        self.skal_opdateres = True # Noget har ændret sig!
        notes = self.seq.bars[self.seq.barNumber]
        redNote = self.redNote
        if key in self.KEY_MAP:
            y, x = self.KEY_MAP[key]
            with self.lock:
                self.grid[y][x] = state % 3
            return
        elif key == "KEY_NUMLOCK" and state == 1:
            self.seq.maxbar = self.barToShow 
            return 
        elif key == "KEY_NUMLOCK" and state == 2 and not self.knop1ModesRed:
            self.knop1ModesRed = True
            if self.knop1Modes == 0:
                self.knop1Modes = self.knop1Modes + 1
                return
            else:
                self.knop1Modes = 0
            return
        elif key == "KEY_NUMLOCK" and state == 0 and self.knop1ModesRed:
            self.knop1ModesRed = False
            return
        elif key == "KEY_NUMLOCK":
            return
        elif "KEY_MIN_INTERESTING" and state == 2 and self.knap2Down == False and self.seq.rec == False:
            self.knap2Down = True
            self.seq.rec = True
            return
        elif self.seq.rec == True and state == 2 and "KEY_MIN_INTERESTING" and self.knap2Down == False:
            self.knap2Down = True
            self.seq.rec = False
            return
        elif state == 0 and  "KEY_MIN_INTERESTING" and self.knap2Down == True:
            self.knap2Down = False
            return

        
        elif self.redNote == None and key == "KEY_VOLUMEDOWN" and state == 1:
            if self.seq.divNumber > 0:
                self.seq.divNumber = self.seq.divNumber - 1
                self.seq.count = 0
                self.seq.x = 0
                self.seq.y = 0
            return
        elif self.redNote == None and key == "KEY_VOLUMEUP" and state == 1:
            if self.seq.divNumber < 6:
                self.seq.divNumber = self.seq.divNumber + 1
            return
        
        elif self.redNote != None and key == "KEY_VOLUMEDOWN" and state == 1:
            repit = notes[redNote[0]][redNote[1]].repit
            if repit > 1:
                notes[redNote[0]][redNote[1]].repit = notes[redNote[0]][redNote[1]].repit - 1
            return
        elif self.redNote != None and key == "KEY_VOLUMEUP" and state == 1:
            repit = notes[redNote[0]][redNote[1]].repit
            if self.seq.divNumber % 2 == 0:
                maxrepit = 3
            else:
                maxrepit = 2
            if repit < maxrepit:
                notes[redNote[0]][redNote[1]].repit = notes[redNote[0]][redNote[1]].repit + 1
            return
        elif self.redNote != None and key == "KEY_BACKSPACE" and state == 1:
            if notes[redNote[0]][redNote[1]].vel < 126:
                notes[redNote[0]][redNote[1]].vel = notes[redNote[0]][redNote[1]].vel + 1
            return 
        elif self.redNote != None and "KEY_SPACEC" and state == 1:
            if notes[redNote[0]][redNote[1]].vel > 2:
                notes[redNote[0]][redNote[1]].vel = notes[redNote[0]][redNote[1]].vel - 1
            return
        
        elif self.redNote == None and key == "KEY_BACKSPACE" and state == 1:
            if self.barToShow < 15:
                self.barToShow = self.barToShow + 1
            return 
        elif self.redNote == None and "KEY_SPACEC" and state == 1:
            if self.barToShow > 0:
                self.barToShow = self.barToShow - 1
            return
        
        

        #if "KEY_SPACEC" and self.seq.barNumber < 3:
           # self.seq.barNumber = self.seq.barNumber + 1    
            #return
        #if "KEY_BACKSPACE":
          #  self.seq.barNumber = self.seq.barNumber - 1
           # return

    # ----------------------------
    # START UI THREAD
    # ----------------------------
    def updatelys(self):
        self.updateLys = False
        
    def start(self):
        self.running = True
        curses.wrapper(self._loop)
    
    def calcTieTo(self, a, b):
        fra = self.redNote
        til = self.tieToNote
        x = self.redNote[0]
        y = self.redNote[1]
        tieIforward = False
        for i in range(4,0):
            for t in range(4,0):
                if i == y and t == x:
                    return
                elif i == a and t == b:
                    tieIforward = True
                    return
                if tieIforward:
                    self.seq.bars[self.seq.barNumber][i][t].value = 144
                    self.seq.bars[self.seq.barNumber][i][t].aktiv = True
        self.skal_opdateres = True
    def setTieTo(self, a, b):
        fra = self.redNote
        til = self.tieToNote
        x = self.redNote[1]
        y = self.redNote[0]
        tieIforward = False
        for i in range(4):
            for t in range(4):
                if i == a and t == b:
                    self.seq.bars[self.seq.barNumber][i][t].value = 144
                    self.seq.bars[self.seq.barNumber][i][t].aktiv = True
                    return
                if i == y and x == t:
                    tieIforward = True
                elif tieIforward:
                    self.seq.bars[self.seq.barNumber][i][t].value = 144
                    self.seq.bars[self.seq.barNumber][i][t].aktiv = True
                
                    
    def getKnop1Text(self):
        if not self.redNote == None and self.knop1Modes == 0:
            return "Vel"
        elif self.redNote == None and self.knop1Modes == 0:
            return "Bar"
        elif not self.redNote == None and self.knop1Modes == 1:
            return "SAB"
        else:
            return "NUl"
    def getknop2topTesxt(self):
        if self.redNote == None:
            return "Div"
        elif not self.redNote == None:
            return "Rat"
        
            
    def updateUI(self, stdscr):
        curses.curs_set(0)
        curses.start_color()
        curses.init_pair(3, curses.COLOR_RED, curses.COLOR_BLACK)
        curses.init_pair(2, curses.COLOR_GREEN, curses.COLOR_BLACK)
        curses.init_pair(1, curses.COLOR_WHITE, curses.COLOR_BLACK)
        curses.init_pair(4, curses.COLOR_BLACK, curses.COLOR_BLACK)
        curses.init_pair(5, curses.COLOR_BLUE, curses.COLOR_BLACK)
        seqnote = self.seq.bars[self.barToShow]
        go = True
        if go :
            with self.lock:
                for y in range(4):
                    for x in range(4):
                        
                        if x > self.seq.divTimes[self.seq.divNumber][1] -1:
                            color = self.COLORS[3]
                        else:
                            color = self.COLORS[self.grid[y][x]]
                        stdscr.attron(curses.color_pair(color))
                        rolls = self.seq.getrepits(seqnote[y][x].repit)
                        if rolls == 3:
                            stdscr.addstr(2 + y * 2, 4 + x * 8, "■■■")
                        if rolls == 2:
                            stdscr.addstr(2 + y * 2, 4 + x * 8, "■ ■")
                        if rolls == 1:
                            stdscr.addstr(2 + y * 2, 4 + x * 8, " ■ ")
                            
                        if self.grid[y][x] == 1 and len(self.seq.notesDown) != 0:
                            self.seq.bars[self.barToShow][y][x].aktiv = True
                            self.seq.bars[self.barToShow][y][x].value = int(self.seq.lastNote)
                        if self.grid[y][x] == 1 and len(self.seq.notesDown) == 0:
                            self.seq.bars[self.barToShow][y][x].aktiv = False
                        if self.grid[y][x] == 2:
                            self.seq.bars[self.barToShow][y][x].aktiv = True
                            self.seq.calcFristNote()
                            self.redNote = y ,x  
                        if self.redNote != None and self.grid[self.redNote[0]][self.redNote[1]] == 0:
                            self.redNote = None
                        if self.redNote != None and self.grid[y][x] == 1:
                            self.setTieTo(y,x)
                        # RETTELSE: Tilføjet specifikke x,y koordinater så tekst ikke flytter sig kaotisk
                        if self.seq.bars[self.barToShow][y][x].aktiv == True:
                            if self.redNote == None:
                                stdscr.addstr(2 + y * 2, 4 + x * 8 + 3, f"{self.midiInfo.noteList[self.seq.bars[self.barToShow][y][x].value]}")
                                self.seq.calcFristNote()
                            elif not self.redNote == None and self.redNote[0] == y and self.redNote[1] == x:
                                stdscr.addstr(2 + y * 2, 4 + x * 8 + 3, f"{self.seq.bars[self.barToShow][y][x].vel}")
                                self.seq.calcFristNote()
                        else:
                            stdscr.addstr(2 + y * 2, 4 + x * 8 + 3, f"   ")
                        
                        # Løbelys
                        if self.seq.barNumber == self.barToShow:
                            if self.step != self.seq.count:
                                self.step = self.step + 1
                                if(self.seq.x == x and self.seq.y == y):
                                    color2 = self.COLORS2[1]
                                    stdscr.attron(curses.color_pair(color2))
                                    stdscr.addstr(3 + y * 2, 4 + x * 8, " ■ ")
                                else:
                                    color2 = self.COLORS2[3]
                                    stdscr.attron(curses.color_pair(color2))
                                    stdscr.addstr(3 + y * 2, 4 + x * 8, " ■ ")
                        
                self.count = -1
                
            if self.seq.play and not self.seq.rec:
                color2 = self.COLORS[1]
            elif self.seq.rec:
                color2 = self.COLORS[2]
            else:
                color2 = self.COLORS[0]
                
            stdscr.attron(curses.color_pair(color2))
            stdscr.addstr(0, 0, f"In:")
            for i in range(8):
                if i < len(self.seq.notesDown):
                    stdscr.addstr(0,  3 +(4 * i), f" {self.midiInfo.noteList[self.seq.notesDown[i]]}")
                else:
                    stdscr.addstr(0,  3 +(4 * i), f"    ")
            stdscr.addstr(10,  0, f"bar:  {self.barToShow + 1} of {self.seq.maxbar + 1}     ")
            stdscr.addstr(11,  0, f"Playing bar:  {self.seq.barNumber +1}    in {self.divTimes[self.seq.divNumber]}       ")
            stdscr.addstr(0, 33 , f"  <--{self.getKnop1Text()}-->    ")
            stdscr.addstr(1, 35 , f"    ■ ")
            stdscr.addstr(2, 35,  f" ■     ■")
            stdscr.addstr(3, 35,  f"■Set Bar■")
            stdscr.addstr(4, 35,  f" ■     ■")
            stdscr.addstr(5,35  , f"    ■ ")
            stdscr.addstr(6, 33 , f"  <--{self.getknop2topTesxt()}--> ")
            stdscr.addstr(7, 35 , f"    ■ ")
            stdscr.addstr(8, 35,  f" ■     ■")
            stdscr.addstr(9, 35,  f"■  Rec  ■")
            stdscr.addstr(10, 35,  f" ■     ■")
            stdscr.addstr(11,35  , f"    ■ ")            
            stdscr.refresh()

    def stop(self):
        self.running = False

    # ----------------------------
    # OPTIMERET RENDER LOOP
    # ----------------------------
    def _loop(self, stdscr):
        stdscr.clear() # Ryd skærmen helt én gang ved start
        
        while self.running:
            # Tjek om sequenceren har flyttet sig eksternt siden sidste frame
            if self.step != self.seq.count :
                self.skal_opdateres = True

            # Tegn KUN hvis der faktisk er sket noget nyt (Input, Noter eller Step-skift)
            if self.skal_opdateres:
                self.updateUI(stdscr)
                self.skal_opdateres = False
            
            # Sove-tid sat drastisk ned. Nu reagerer dine MIDI-beskeder lynhurtigt (2ms delay)
            # uden at kvæle processoren, fordi den ikke kalder den tunge updateUI() konstant.
            time.sleep(0.002)
